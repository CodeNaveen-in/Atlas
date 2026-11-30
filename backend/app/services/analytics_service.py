"""
Atlas Analytics Service.

Calculates analytics from actual stored task data.
No fabricated metrics — all calculations use real database records.
"""

from datetime import date, timedelta
from sqlalchemy import func
from app import db
from app.models.project import Project
from app.models.day_plan import DayPlan
from app.models.task import Task
from app.models.daily_progress import DailyProgress
from app.models.project_review import ProjectReview


class AnalyticsService:

    @staticmethod
    def get_project_analytics(project_id: int) -> dict:
        """Get comprehensive analytics for a project."""
        project = db.session.get(Project, project_id)
        if not project:
            return {}

        # Overall completion
        total_tasks = Task.query.join(DayPlan).filter(DayPlan.project_id == project_id).count()
        completed_tasks = Task.query.join(DayPlan).filter(
            DayPlan.project_id == project_id,
            Task.is_completed == True
        ).count()

        overall_completion = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

        # Daily completions
        day_plans = DayPlan.query.filter_by(project_id=project_id).order_by(DayPlan.day_number).all()
        daily_completions = []
        for dp in day_plans:
            tasks = dp.tasks.all()
            day_total = len(tasks)
            day_completed = sum(1 for t in tasks if t.is_completed)
            day_pct = (day_completed / day_total * 100) if day_total > 0 else 0
            daily_completions.append({
                'day_number': dp.day_number,
                'date': dp.date.isoformat() if dp.date else None,
                'completed': day_completed,
                'total': day_total,
                'percentage': round(day_pct, 1),
                'theme': dp.theme,
            })

        # Weekly performance
        weekly_performance = AnalyticsService._calculate_weekly_performance(project_id)

        # Streak
        streak = AnalyticsService.calculate_streak(project_id)

        # Missed activities
        missed = Task.query.join(DayPlan).filter(
            DayPlan.project_id == project_id,
            Task.is_completed == False
        ).count()

        # Category data
        category_data = {
            'category': project.category,
            'title': project.title,
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
        }

        return {
            'overall_completion': round(overall_completion, 1),
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'remaining_tasks': total_tasks - completed_tasks,
            'daily_completions': daily_completions,
            'weekly_performance': weekly_performance,
            'streak': streak,
            'missed_activities': missed,
            'category_data': category_data,
            'days_completed': sum(1 for dc in daily_completions if dc['percentage'] > 0),
            'total_days': len(daily_completions),
        }

    @staticmethod
    def _calculate_weekly_performance(project_id: int) -> list:
        """Calculate weekly performance breakdown."""
        weeks = [
            {'week': 1, 'start': 1, 'end': 7, 'label': 'Week 1'},
            {'week': 2, 'start': 8, 'end': 14, 'label': 'Week 2'},
            {'week': 3, 'start': 15, 'end': 21, 'label': 'Week 3'},
            {'week': 4, 'start': 22, 'end': 28, 'label': 'Week 4'},
            {'week': 5, 'start': 29, 'end': 30, 'label': 'Final Days'},
        ]
        result = []
        for w in weeks:
            total = Task.query.join(DayPlan).filter(
                DayPlan.project_id == project_id,
                DayPlan.day_number >= w['start'],
                DayPlan.day_number <= w['end']
            ).count()
            completed = Task.query.join(DayPlan).filter(
                DayPlan.project_id == project_id,
                DayPlan.day_number >= w['start'],
                DayPlan.day_number <= w['end'],
                Task.is_completed == True
            ).count()
            pct = (completed / total * 100) if total > 0 else 0
            result.append({
                'week': w['week'],
                'label': w['label'],
                'completed': completed,
                'total': total,
                'percentage': round(pct, 1),
            })
        return result

    @staticmethod
    def calculate_streak(project_id: int) -> int:
        """Calculate consecutive days with at least one completed task."""
        completed_tasks = Task.query.join(DayPlan).filter(
            DayPlan.project_id == project_id, Task.is_completed.is_(True),
            Task.completed_at.isnot(None)
        ).all()
        completed_dates = {task.completed_at.date() for task in completed_tasks}
        today = date.today()
        cursor = today if today in completed_dates else today - timedelta(days=1)
        streak = 0
        while cursor in completed_dates:
            streak += 1
            cursor -= timedelta(days=1)
        return streak

    @staticmethod
    def get_dashboard_summary(user_id: int) -> dict:
        """Get dashboard summary for a user."""
        projects = Project.query.filter_by(user_id=user_id).all()
        active_projects = [p for p in projects if p.status == 'active']

        # Today's info
        today = date.today()
        today_tasks = []
        current_project = None
        current_day = None

        for project in active_projects:
            if project.start_date:
                day_offset = (today - project.start_date).days + 1
                if 1 <= day_offset <= 30:
                    day_plan = DayPlan.query.filter_by(
                        project_id=project.id, day_number=day_offset
                    ).first()
                    if day_plan:
                        current_project = project
                        current_day = day_plan
                        today_tasks = [t.to_dict() for t in day_plan.tasks.all()]
                        break

        # Overall stats across all active projects
        total_tasks_all = 0
        completed_tasks_all = 0
        for p in active_projects:
            total = Task.query.join(DayPlan).filter(DayPlan.project_id == p.id).count()
            completed = Task.query.join(DayPlan).filter(
                DayPlan.project_id == p.id, Task.is_completed == True
            ).count()
            total_tasks_all += total
            completed_tasks_all += completed

        overall_pct = (completed_tasks_all / total_tasks_all * 100) if total_tasks_all > 0 else 0

        # Project summaries
        project_summaries = []
        for p in projects:
            total = Task.query.join(DayPlan).filter(DayPlan.project_id == p.id).count()
            completed = Task.query.join(DayPlan).filter(
                DayPlan.project_id == p.id, Task.is_completed == True
            ).count()
            pct = (completed / total * 100) if total > 0 else 0

            current_day_num = None
            if p.start_date:
                current_day_num = min(max((today - p.start_date).days + 1, 1), 30)

            project_summaries.append({
                **p.to_dict(),
                'progress': round(pct, 1),
                'completed_tasks': completed,
                'total_tasks': total,
                'current_day': current_day_num,
            })

        # Category overview
        category_counts: dict = {}
        for p in projects:
            cat = p.category
            if cat not in category_counts:
                category_counts[cat] = {'count': 0, 'active': 0}
            category_counts[cat]['count'] += 1
            if p.status == 'active':
                category_counts[cat]['active'] += 1

        # Streak for active project
        streak = 0
        if current_project:
            streak = AnalyticsService.calculate_streak(current_project.id)

        return {
            'user_projects': project_summaries,
            'active_project': current_project.to_dict() if current_project else None,
            'today': {
                'day_plan': current_day.to_dict() if current_day else None,
                'tasks': today_tasks,
                'date': today.isoformat(),
            },
            'stats': {
                'total_tasks': total_tasks_all,
                'completed_tasks': completed_tasks_all,
                'overall_completion': round(overall_pct, 1),
                'active_projects_count': len(active_projects),
                'total_projects_count': len(projects),
                'streak': streak,
            },
            'categories': category_counts,
        }

    @staticmethod
    def get_project_review(project_id: int) -> dict:
        """Generate or retrieve a monthly review for a project."""
        project = db.session.get(Project, project_id)
        if not project:
            return {}

        analytics = AnalyticsService.get_project_analytics(project_id)
        weekly = analytics['weekly_performance']

        # Find best performing week
        best_week = max(weekly, key=lambda w: w['percentage']) if weekly else None
        best_week_num = best_week['week'] if best_week else None

        # Find most consistent period (least variance in daily completion)
        daily = analytics['daily_completions']
        most_consistent_period = "Week 1"
        if len(daily) >= 7:
            week_variances = []
            for i in range(0, min(28, len(daily)), 7):
                week_days = daily[i:i+7]
                if week_days:
                    pcts = [d['percentage'] for d in week_days]
                    avg = sum(pcts) / len(pcts) if pcts else 0
                    variance = sum((p - avg) ** 2 for p in pcts) / len(pcts) if pcts else float('inf')
                    week_variances.append((f"Week {i//7 + 1}", variance, avg))
            if week_variances:
                # Most consistent = lowest variance with decent average
                best_consistent = min(week_variances, key=lambda x: x[1])
                most_consistent_period = best_consistent[0]

        # Generate observations
        observations = []
        overall = analytics['overall_completion']
        if overall >= 80:
            observations.append("Excellent commitment! You completed over 80% of your planned activities.")
        elif overall >= 60:
            observations.append("Good progress! You completed the majority of your activities.")
        elif overall >= 40:
            observations.append("Moderate engagement. There's room to improve your consistency.")
        else:
            observations.append("This was a challenging month. Consider adjusting the difficulty or time commitment.")

        if best_week and best_week['percentage'] > 0:
            observations.append(f"Your strongest performance was during {best_week['label']} with {best_week['percentage']}% completion.")

        streak = analytics['streak']
        if streak >= 7:
            observations.append(f"Impressive consistency! You maintained a {streak}-day streak.")
        elif streak >= 3:
            observations.append(f"You built a {streak}-day streak. Keep building momentum!")

        if analytics['missed_activities'] > 0:
            observations.append(f"You have {analytics['missed_activities']} incomplete activities. Review which ones to prioritize.")

        # Suggestions
        suggestions = []
        if overall < 60:
            suggestions.append("Consider reducing daily task count or time commitment for more sustainable progress.")
        if overall >= 60:
            suggestions.append("You're ready to increase the challenge. Try a higher difficulty next time.")
        suggestions.append(f"Continue building on your {project.category} skills with a new 30-day project.")
        if analytics['missed_activities'] > analytics['completed_tasks']:
            suggestions.append("Focus on building daily consistency before increasing task difficulty.")
        suggestions.append("Review your daily schedule to find the optimal time for your activities.")

        review_data = {
            'project': project.to_dict(),
            'overall_completion': overall,
            'total_completed_tasks': analytics['completed_tasks'],
            'total_tasks': analytics['total_tasks'],
            'best_performing_week': best_week_num,
            'best_performing_week_detail': best_week,
            'most_consistent_period': most_consistent_period,
            'weekly_performance': weekly,
            'missed_activities': analytics['missed_activities'],
            'streak': streak,
            'observations': observations,
            'suggestions': suggestions,
            'daily_completions': analytics['daily_completions'],
        }

        # Save/update review in database
        existing_review = ProjectReview.query.filter_by(project_id=project_id).first()
        if existing_review:
            existing_review.overall_completion = overall
            existing_review.best_performing_week = best_week_num
            existing_review.total_completed_tasks = analytics['completed_tasks']
            existing_review.total_tasks = analytics['total_tasks']
            existing_review.review_summary = '; '.join(observations)
            existing_review.suggestions = '; '.join(suggestions)
        else:
            review = ProjectReview(
                project_id=project_id,
                overall_completion=overall,
                best_performing_week=best_week_num,
                total_completed_tasks=analytics['completed_tasks'],
                total_tasks=analytics['total_tasks'],
                review_summary='; '.join(observations),
                suggestions='; '.join(suggestions),
            )
            db.session.add(review)

        db.session.commit()
        return review_data
