"""
Atlas 30-Day Roadmap Generator Service.

Generates personalized 30-day action plans based on category, goal,
skill level, and preferences. Designed to be modular so an LLM API
can replace the template logic later.
"""

import random
from typing import List, Dict, Any

# ---------------------------------------------------------------------------
# Category-specific activity pools
# ---------------------------------------------------------------------------

ACTIVITY_POOLS: Dict[str, Dict[str, List[Dict[str, Any]]]] = {
    "academic": {
        "foundation": [
            {"title": "Assess current knowledge", "description": "Take a self-assessment quiz to identify your starting point and knowledge gaps.", "base_minutes": 30},
            {"title": "Set learning milestones", "description": "Define clear weekly learning goals and break them into daily sub-goals.", "base_minutes": 20},
            {"title": "Gather study resources", "description": "Collect textbooks, online courses, and reference materials for your subject.", "base_minutes": 25},
            {"title": "Create a study environment", "description": "Set up a distraction-free workspace and organize your study materials.", "base_minutes": 15},
            {"title": "Review fundamentals", "description": "Revisit core concepts and foundational principles of your subject area.", "base_minutes": 40},
            {"title": "Build a concept map", "description": "Create a visual map of key topics and how they connect to each other.", "base_minutes": 30},
            {"title": "Practice basic problems", "description": "Solve introductory-level practice problems to build confidence.", "base_minutes": 35},
            {"title": "Read introductory material", "description": "Read the first chapter or introductory section of your primary resource.", "base_minutes": 30},
            {"title": "Take handwritten notes", "description": "Summarize key concepts in your own words using handwritten notes.", "base_minutes": 25},
            {"title": "Watch an educational video", "description": "Watch a tutorial or lecture video on a foundational topic.", "base_minutes": 30},
            {"title": "Create flashcards", "description": "Make flashcards for key terms, formulas, or concepts you need to memorize.", "base_minutes": 20},
            {"title": "Join a study group or forum", "description": "Find an online community or study group related to your subject.", "base_minutes": 15},
        ],
        "development": [
            {"title": "Deep-dive study session", "description": "Spend focused time studying an intermediate topic in depth.", "base_minutes": 45},
            {"title": "Solve practice problems", "description": "Work through a set of intermediate-level practice problems.", "base_minutes": 40},
            {"title": "Teach a concept to someone", "description": "Explain a concept you've learned to a friend or write a teaching summary.", "base_minutes": 25},
            {"title": "Review and correct mistakes", "description": "Go through previous problems, identify errors, and understand why they happened.", "base_minutes": 30},
            {"title": "Create summary sheets", "description": "Condense your notes into one-page summary sheets for each topic.", "base_minutes": 25},
            {"title": "Timed practice drill", "description": "Complete a set of problems under timed conditions to build speed.", "base_minutes": 35},
            {"title": "Cross-reference sources", "description": "Compare explanations from different sources to deepen understanding.", "base_minutes": 30},
            {"title": "Work on a mini-project", "description": "Apply your knowledge to a small project or case study.", "base_minutes": 45},
            {"title": "Review flashcards", "description": "Use spaced repetition to review your flashcards and reinforce memory.", "base_minutes": 15},
            {"title": "Attempt challenging problems", "description": "Try problems slightly above your current level to push your limits.", "base_minutes": 40},
            {"title": "Write a topic explanation", "description": "Write a clear explanation of a concept as if teaching a beginner.", "base_minutes": 30},
            {"title": "Practice active recall", "description": "Close your notes and try to recall key concepts from memory.", "base_minutes": 20},
        ],
        "improvement": [
            {"title": "Advanced problem-solving", "description": "Tackle complex, multi-step problems that combine multiple concepts.", "base_minutes": 50},
            {"title": "Mock test session", "description": "Take a full-length practice test under exam-like conditions.", "base_minutes": 60},
            {"title": "Analyze test results", "description": "Review your mock test, identify weak areas, and plan targeted revision.", "base_minutes": 30},
            {"title": "Speed-building exercises", "description": "Practice solving problems faster while maintaining accuracy.", "base_minutes": 35},
            {"title": "Peer discussion", "description": "Discuss difficult topics with peers or participate in a study group session.", "base_minutes": 30},
            {"title": "Apply knowledge practically", "description": "Use what you've learned in a real-world scenario or applied exercise.", "base_minutes": 40},
            {"title": "Deep revision session", "description": "Thoroughly revise all topics covered so far, focusing on weak areas.", "base_minutes": 45},
            {"title": "Create practice tests", "description": "Design your own practice questions to test your understanding.", "base_minutes": 30},
            {"title": "Master difficult concepts", "description": "Focus on the hardest topics and work through them until comfortable.", "base_minutes": 50},
            {"title": "Interleaved practice", "description": "Mix problems from different topics to improve flexible thinking.", "base_minutes": 40},
        ],
        "evaluation": [
            {"title": "Comprehensive review", "description": "Review all major topics and concepts covered during the 30-day period.", "base_minutes": 50},
            {"title": "Full practice exam", "description": "Complete a comprehensive practice exam covering all material.", "base_minutes": 60},
            {"title": "Identify remaining gaps", "description": "Assess which areas still need improvement and create a plan forward.", "base_minutes": 25},
            {"title": "Reflect on learning journey", "description": "Journal about what you've learned, what worked, and what didn't.", "base_minutes": 20},
            {"title": "Solve advanced challenges", "description": "Attempt the most difficult problems to test the limits of your knowledge.", "base_minutes": 45},
            {"title": "Teach a full topic", "description": "Prepare and deliver a complete explanation of a complex topic.", "base_minutes": 35},
            {"title": "Create a study plan for next month", "description": "Based on your progress, outline goals and strategies for continued learning.", "base_minutes": 25},
            {"title": "Celebrate progress", "description": "Acknowledge how far you've come and reward yourself for consistent effort.", "base_minutes": 10},
        ],
    },
    "health": {
        "foundation": [
            {"title": "Health assessment", "description": "Record your current fitness level, weight, energy, and health habits.", "base_minutes": 20},
            {"title": "Set health goals", "description": "Define specific, measurable health goals for the next 30 days.", "base_minutes": 15},
            {"title": "Light walking", "description": "Go for a 20-30 minute walk at a comfortable pace.", "base_minutes": 25},
            {"title": "Hydration tracking", "description": "Drink at least 8 glasses of water and track your intake.", "base_minutes": 5},
            {"title": "Stretching routine", "description": "Complete a 10-15 minute full-body stretching session.", "base_minutes": 15},
            {"title": "Meal planning", "description": "Plan healthy meals for the next few days with balanced nutrition.", "base_minutes": 25},
            {"title": "Sleep schedule setup", "description": "Set a consistent bedtime and wake-up time and start following it.", "base_minutes": 10},
            {"title": "Bodyweight exercises", "description": "Complete a basic bodyweight workout: squats, push-ups, planks.", "base_minutes": 20},
            {"title": "Mindful eating practice", "description": "Eat one meal slowly and mindfully, paying attention to each bite.", "base_minutes": 20},
            {"title": "Deep breathing exercises", "description": "Practice 10 minutes of deep breathing or box breathing for stress relief.", "base_minutes": 10},
            {"title": "Prepare a healthy meal", "description": "Cook a nutritious meal from scratch instead of ordering food.", "base_minutes": 30},
            {"title": "Screen-free evening", "description": "Spend the last hour before bed without screens to improve sleep quality.", "base_minutes": 15},
        ],
        "development": [
            {"title": "Moderate cardio workout", "description": "Complete a 30-minute cardio session: jogging, cycling, or swimming.", "base_minutes": 35},
            {"title": "Strength training", "description": "Complete a strength workout targeting a specific muscle group.", "base_minutes": 35},
            {"title": "Yoga session", "description": "Follow a guided yoga session focusing on flexibility and balance.", "base_minutes": 30},
            {"title": "Meal prep", "description": "Prepare healthy meals and snacks for the next 2-3 days.", "base_minutes": 40},
            {"title": "Track macronutrients", "description": "Log your food intake and review your protein, carbs, and fat balance.", "base_minutes": 15},
            {"title": "Active recovery walk", "description": "Take a longer walk outdoors to aid recovery and clear your mind.", "base_minutes": 30},
            {"title": "Try a new healthy recipe", "description": "Cook a new nutritious recipe you haven't tried before.", "base_minutes": 35},
            {"title": "HIIT workout", "description": "Complete a high-intensity interval training session.", "base_minutes": 25},
            {"title": "Flexibility training", "description": "Dedicate time to deep stretching and mobility work.", "base_minutes": 20},
            {"title": "Sleep quality review", "description": "Assess your sleep patterns and identify improvements.", "base_minutes": 10},
            {"title": "Core strengthening", "description": "Complete a focused core workout: planks, crunches, leg raises.", "base_minutes": 20},
            {"title": "Outdoor activity", "description": "Engage in an outdoor physical activity like hiking, cycling, or sports.", "base_minutes": 40},
        ],
        "improvement": [
            {"title": "Challenging workout", "description": "Push yourself with a more intense workout than usual.", "base_minutes": 40},
            {"title": "Full-body circuit", "description": "Complete a full-body circuit training session with minimal rest.", "base_minutes": 35},
            {"title": "Advanced yoga or stretching", "description": "Try more challenging yoga poses or deeper stretches.", "base_minutes": 30},
            {"title": "Nutrition optimization", "description": "Review and fine-tune your diet based on your energy and performance.", "base_minutes": 20},
            {"title": "Endurance challenge", "description": "Increase the duration or intensity of your cardio by 15-20%.", "base_minutes": 45},
            {"title": "Mental health check-in", "description": "Journal about your mental well-being and stress levels.", "base_minutes": 15},
            {"title": "Progressive overload", "description": "Increase weights, reps, or sets in your strength training.", "base_minutes": 35},
            {"title": "Active lifestyle assessment", "description": "Track your daily movement beyond workouts (steps, stairs, etc.).", "base_minutes": 10},
            {"title": "Sport or physical game", "description": "Play a sport or physical game for fun and fitness.", "base_minutes": 45},
            {"title": "Recovery and self-care", "description": "Foam rolling, massage, or relaxation techniques for recovery.", "base_minutes": 20},
        ],
        "evaluation": [
            {"title": "Fitness re-assessment", "description": "Measure your fitness metrics and compare with Day 1 baseline.", "base_minutes": 25},
            {"title": "30-day health reflection", "description": "Journal about your health journey, wins, and challenges.", "base_minutes": 20},
            {"title": "Personal best attempt", "description": "Try to set a personal best in an exercise or activity.", "base_minutes": 35},
            {"title": "Review nutrition habits", "description": "Assess how your eating habits have changed over the month.", "base_minutes": 15},
            {"title": "Create next month's plan", "description": "Design a health plan for the next 30 days based on what you learned.", "base_minutes": 25},
            {"title": "Full workout", "description": "Complete a comprehensive workout combining all your improvements.", "base_minutes": 40},
            {"title": "Sleep quality review", "description": "Review your sleep patterns over the month and note improvements.", "base_minutes": 15},
            {"title": "Celebrate health progress", "description": "Acknowledge your health improvements and reward your consistency.", "base_minutes": 10},
        ],
    },
    "social": {
        "foundation": [
            {"title": "Social self-assessment", "description": "Reflect on your current social skills, strengths, and areas for growth.", "base_minutes": 20},
            {"title": "Set social goals", "description": "Define specific social skills you want to develop this month.", "base_minutes": 15},
            {"title": "Start a conversation", "description": "Initiate a meaningful conversation with someone new or familiar.", "base_minutes": 15},
            {"title": "Practice active listening", "description": "In your next conversation, focus entirely on listening without planning your response.", "base_minutes": 20},
            {"title": "Contact an old friend", "description": "Reach out to someone you haven't spoken with in a while.", "base_minutes": 15},
            {"title": "Body language awareness", "description": "Pay attention to your body language in interactions: eye contact, posture, gestures.", "base_minutes": 15},
            {"title": "Observe social interactions", "description": "Watch how confident communicators interact and note what they do well.", "base_minutes": 20},
            {"title": "Gratitude message", "description": "Send a heartfelt thank-you or appreciation message to someone.", "base_minutes": 10},
            {"title": "Small talk practice", "description": "Practice casual conversation with a colleague, neighbor, or stranger.", "base_minutes": 15},
            {"title": "Read about communication", "description": "Read an article or chapter about effective communication skills.", "base_minutes": 25},
            {"title": "Social reflection journal", "description": "Write about a recent social interaction — what went well and what you'd improve.", "base_minutes": 15},
            {"title": "Compliment someone genuinely", "description": "Give someone a sincere, specific compliment.", "base_minutes": 5},
        ],
        "development": [
            {"title": "Lead a group conversation", "description": "Take the initiative to guide a group discussion or activity.", "base_minutes": 25},
            {"title": "Practice storytelling", "description": "Prepare and share a brief personal story in a conversation.", "base_minutes": 20},
            {"title": "Deep conversation", "description": "Have a meaningful, deeper conversation about values, goals, or experiences.", "base_minutes": 30},
            {"title": "Networking outreach", "description": "Connect with someone in your field or area of interest.", "base_minutes": 20},
            {"title": "Handle a difficult conversation", "description": "Practice addressing a sensitive topic with tact and empathy.", "base_minutes": 25},
            {"title": "Public speaking practice", "description": "Practice speaking in front of a mirror or record yourself.", "base_minutes": 20},
            {"title": "Ask thoughtful questions", "description": "In conversations today, focus on asking open-ended, thoughtful questions.", "base_minutes": 15},
            {"title": "Attend a social event", "description": "Go to a meetup, gathering, or social event and practice mingling.", "base_minutes": 45},
            {"title": "Conflict resolution practice", "description": "Reflect on a past conflict and think about how you could handle it better.", "base_minutes": 20},
            {"title": "Express boundaries kindly", "description": "Practice saying no or setting a boundary in a respectful way.", "base_minutes": 15},
            {"title": "Empathy exercise", "description": "Try to understand someone else's perspective on a topic you disagree on.", "base_minutes": 20},
            {"title": "Follow up with contacts", "description": "Follow up with people you've recently connected with.", "base_minutes": 15},
        ],
        "improvement": [
            {"title": "Give a mini-presentation", "description": "Present a topic for 3-5 minutes to friends, family, or colleagues.", "base_minutes": 30},
            {"title": "Advanced networking", "description": "Reach out to someone you admire and start a professional conversation.", "base_minutes": 25},
            {"title": "Organize a group activity", "description": "Plan and lead a small social event or group activity.", "base_minutes": 35},
            {"title": "Practice assertiveness", "description": "Express your opinion confidently in a discussion or meeting.", "base_minutes": 20},
            {"title": "Mentor or teach someone", "description": "Share your knowledge or skills with someone who could benefit.", "base_minutes": 30},
            {"title": "Handle rejection gracefully", "description": "Reflect on a rejection experience and practice reframing it positively.", "base_minutes": 15},
            {"title": "Cross-cultural conversation", "description": "Have a conversation with someone from a different background.", "base_minutes": 25},
            {"title": "Volunteer or help someone", "description": "Offer your time or help to someone in need.", "base_minutes": 30},
            {"title": "Record yourself speaking", "description": "Record a short talk and review it for areas to improve.", "base_minutes": 20},
            {"title": "Practice persuasion", "description": "In a conversation, practice presenting an idea convincingly.", "base_minutes": 20},
        ],
        "evaluation": [
            {"title": "Social skills re-assessment", "description": "Compare your current social comfort level to your Day 1 assessment.", "base_minutes": 20},
            {"title": "Relationship inventory", "description": "Review the relationships you've built or strengthened this month.", "base_minutes": 20},
            {"title": "Reflect on growth", "description": "Journal about how your social confidence has changed.", "base_minutes": 20},
            {"title": "Thank your supporters", "description": "Reach out to people who helped you grow this month and thank them.", "base_minutes": 15},
            {"title": "Plan next month's social goals", "description": "Set new social challenges for the next 30 days.", "base_minutes": 20},
            {"title": "Host a gathering", "description": "Organize a small gathering or online hangout with friends.", "base_minutes": 35},
            {"title": "Public speaking milestone", "description": "Deliver a brief talk or toast in front of a small audience.", "base_minutes": 25},
            {"title": "Celebrate connections", "description": "Acknowledge the meaningful connections you've made this month.", "base_minutes": 10},
        ],
    },
    "content": {
        "foundation": [
            {"title": "Content audit", "description": "Review your existing content, channels, and online presence.", "base_minutes": 25},
            {"title": "Define your niche", "description": "Clarify your content focus, target audience, and unique angle.", "base_minutes": 20},
            {"title": "Research your audience", "description": "Study what your target audience wants, their pain points, and interests.", "base_minutes": 30},
            {"title": "Content ideation", "description": "Brainstorm 10+ content ideas that align with your niche.", "base_minutes": 25},
            {"title": "Study successful creators", "description": "Analyze 3-5 successful creators in your space. Note what works.", "base_minutes": 30},
            {"title": "Set up your tools", "description": "Prepare your content creation tools: camera, mic, editing software, etc.", "base_minutes": 20},
            {"title": "Create a content calendar", "description": "Plan your content schedule for the next 2 weeks.", "base_minutes": 25},
            {"title": "Write your first draft", "description": "Write a draft for your first piece of content.", "base_minutes": 35},
            {"title": "Learn a creation skill", "description": "Watch a tutorial on a content creation skill: editing, writing, filming.", "base_minutes": 30},
            {"title": "Platform research", "description": "Research the best practices for your chosen platform(s).", "base_minutes": 25},
            {"title": "Brand identity basics", "description": "Define your brand voice, colors, and visual style.", "base_minutes": 20},
            {"title": "Create a simple piece", "description": "Create a simple, low-pressure piece of content to get started.", "base_minutes": 30},
        ],
        "development": [
            {"title": "Script writing", "description": "Write a detailed script or outline for a content piece.", "base_minutes": 35},
            {"title": "Record content", "description": "Record a video, podcast episode, or create visual content.", "base_minutes": 40},
            {"title": "Edit and refine", "description": "Edit your recorded content for quality and clarity.", "base_minutes": 40},
            {"title": "Publish content", "description": "Publish a finished piece of content on your chosen platform.", "base_minutes": 20},
            {"title": "Engage with your audience", "description": "Respond to comments, messages, and engage with your community.", "base_minutes": 20},
            {"title": "Learn advanced techniques", "description": "Study an advanced content creation technique or tool.", "base_minutes": 30},
            {"title": "Analyze performance", "description": "Review the analytics of your published content. What resonated?", "base_minutes": 20},
            {"title": "Collaborate with others", "description": "Reach out to another creator for a collaboration or feature.", "base_minutes": 25},
            {"title": "Repurpose content", "description": "Take an existing piece and adapt it for a different format or platform.", "base_minutes": 30},
            {"title": "Thumbnail/cover design", "description": "Design an eye-catching thumbnail or cover for your content.", "base_minutes": 25},
            {"title": "SEO or hashtag research", "description": "Research keywords, hashtags, or tags to improve discoverability.", "base_minutes": 20},
            {"title": "Content batch creation", "description": "Create multiple pieces of content in one focused session.", "base_minutes": 50},
        ],
        "improvement": [
            {"title": "Advanced editing session", "description": "Apply more sophisticated editing techniques to elevate quality.", "base_minutes": 45},
            {"title": "Storytelling masterclass", "description": "Study and practice narrative storytelling in your content.", "base_minutes": 35},
            {"title": "A/B test content", "description": "Create two versions of similar content and compare performance.", "base_minutes": 40},
            {"title": "Build a content series", "description": "Plan and start producing a multi-part content series.", "base_minutes": 35},
            {"title": "Community building", "description": "Actively work on building and nurturing your audience community.", "base_minutes": 25},
            {"title": "Cross-platform strategy", "description": "Adapt your best content for a new platform.", "base_minutes": 30},
            {"title": "Guest content or feature", "description": "Create content featuring or collaborating with someone else.", "base_minutes": 40},
            {"title": "Quality over quantity focus", "description": "Create one high-quality piece instead of multiple quick ones.", "base_minutes": 50},
            {"title": "Audience survey or poll", "description": "Ask your audience what they want to see more of.", "base_minutes": 15},
            {"title": "Professional skill upgrade", "description": "Invest time in a professional course for a creation skill.", "base_minutes": 40},
        ],
        "evaluation": [
            {"title": "Content performance review", "description": "Analyze all content published this month. Top performers and why.", "base_minutes": 30},
            {"title": "Audience growth assessment", "description": "Review follower/subscriber growth and engagement metrics.", "base_minutes": 20},
            {"title": "Portfolio update", "description": "Update your portfolio or showcase with your best recent work.", "base_minutes": 25},
            {"title": "30-day content reflection", "description": "Journal about your content creation journey, lessons, and growth.", "base_minutes": 20},
            {"title": "Plan next month's strategy", "description": "Create a content strategy for the next 30 days based on learnings.", "base_minutes": 25},
            {"title": "Create a highlight reel", "description": "Compile your best moments or content into a highlight piece.", "base_minutes": 35},
            {"title": "Thank your audience", "description": "Create a piece of content thanking your audience for their support.", "base_minutes": 20},
            {"title": "Set ambitious next goals", "description": "Define stretch goals for your content creation journey going forward.", "base_minutes": 15},
        ],
    },
    "spirituality": {
        "foundation": [
            {"title": "Inner reflection", "description": "Spend quiet time reflecting on your current mental and spiritual state.", "base_minutes": 15},
            {"title": "Set spiritual intentions", "description": "Define what spiritual growth means to you and what you want to cultivate.", "base_minutes": 20},
            {"title": "Guided meditation", "description": "Follow a guided meditation for beginners (use an app or video).", "base_minutes": 15},
            {"title": "Gratitude journal", "description": "Write down 5 things you're grateful for today.", "base_minutes": 10},
            {"title": "Mindful breathing", "description": "Practice 10 minutes of focused breathing: inhale for 4, hold for 4, exhale for 4.", "base_minutes": 10},
            {"title": "Digital detox hour", "description": "Spend one hour completely disconnected from all digital devices.", "base_minutes": 15},
            {"title": "Nature connection", "description": "Spend time outdoors, observing nature with full attention.", "base_minutes": 20},
            {"title": "Read spiritual text", "description": "Read a passage from a spiritual or philosophical book.", "base_minutes": 20},
            {"title": "Evening reflection", "description": "Before bed, reflect on the day: what brought joy, what brought stress.", "base_minutes": 15},
            {"title": "Body scan meditation", "description": "Practice a body scan meditation, noticing sensations from head to toe.", "base_minutes": 15},
            {"title": "Acts of kindness", "description": "Perform one intentional act of kindness today.", "base_minutes": 10},
            {"title": "Morning intention setting", "description": "Start your day by setting a positive intention for how you want to show up.", "base_minutes": 10},
        ],
        "development": [
            {"title": "Extended meditation", "description": "Meditate for 20 minutes, focusing on breath or a mantra.", "base_minutes": 25},
            {"title": "Deep journaling", "description": "Write about your emotions, fears, hopes, or a question you're sitting with.", "base_minutes": 25},
            {"title": "Loving-kindness meditation", "description": "Practice metta meditation, sending love to yourself and others.", "base_minutes": 20},
            {"title": "Mindful walking", "description": "Take a slow, mindful walk, paying attention to each step and breath.", "base_minutes": 20},
            {"title": "Gratitude letter", "description": "Write a detailed gratitude letter to someone who impacted your life.", "base_minutes": 25},
            {"title": "Forgiveness practice", "description": "Reflect on something you need to forgive — in yourself or someone else.", "base_minutes": 20},
            {"title": "Creative expression", "description": "Express your inner world through art, music, writing, or another creative form.", "base_minutes": 30},
            {"title": "Values exploration", "description": "Identify your top 5 personal values and reflect on how you live them.", "base_minutes": 25},
            {"title": "Silent meal", "description": "Eat a meal in complete silence, savoring each bite mindfully.", "base_minutes": 20},
            {"title": "Listen to wisdom talks", "description": "Listen to a talk, podcast, or lecture on spiritual or philosophical wisdom.", "base_minutes": 25},
            {"title": "Energy awareness", "description": "Notice what activities, people, and environments give or drain your energy.", "base_minutes": 15},
            {"title": "Compassion practice", "description": "Practice compassion toward someone you find difficult.", "base_minutes": 15},
        ],
        "improvement": [
            {"title": "Longer meditation session", "description": "Extend your meditation to 25-30 minutes.", "base_minutes": 30},
            {"title": "Shadow work journaling", "description": "Explore a difficult emotion or pattern and write about its roots.", "base_minutes": 30},
            {"title": "Half-day digital detox", "description": "Spend half a day without any digital devices.", "base_minutes": 20},
            {"title": "Service to others", "description": "Dedicate time to helping others through volunteering or support.", "base_minutes": 35},
            {"title": "Deep nature immersion", "description": "Spend extended time in nature with no agenda — just be present.", "base_minutes": 30},
            {"title": "Mindfulness throughout the day", "description": "Practice being fully present in every activity you do today.", "base_minutes": 15},
            {"title": "Philosophical reading", "description": "Read and reflect on a philosophical or spiritual text.", "base_minutes": 30},
            {"title": "Emotional awareness practice", "description": "Throughout the day, notice and name your emotions without judgment.", "base_minutes": 15},
            {"title": "Create a personal ritual", "description": "Design a morning or evening ritual that supports your spiritual growth.", "base_minutes": 20},
            {"title": "Practice non-judgment", "description": "Spend the day observing without labeling things as good or bad.", "base_minutes": 15},
        ],
        "evaluation": [
            {"title": "30-day spiritual reflection", "description": "Review your spiritual growth journey over the past month.", "base_minutes": 25},
            {"title": "Inner peace assessment", "description": "Rate your current sense of inner peace compared to Day 1.", "base_minutes": 15},
            {"title": "Gratitude compilation", "description": "Compile all your gratitude entries from the month and notice themes.", "base_minutes": 20},
            {"title": "Extended meditation", "description": "Complete your longest meditation session yet.", "base_minutes": 30},
            {"title": "Letter to future self", "description": "Write a letter to your future self about your spiritual aspirations.", "base_minutes": 20},
            {"title": "Share your journey", "description": "Share what you've learned with someone close to you.", "base_minutes": 20},
            {"title": "Set spiritual goals forward", "description": "Define spiritual practices you want to continue and new ones to try.", "base_minutes": 20},
            {"title": "Celebrate inner growth", "description": "Acknowledge the internal shifts and growth you've experienced.", "base_minutes": 10},
        ],
    },
    "custom": {
        "foundation": [
            {"title": "Self-assessment", "description": "Evaluate your current skill level and identify starting strengths and gaps.", "base_minutes": 25},
            {"title": "Set clear goals", "description": "Define specific, measurable goals for the next 30 days.", "base_minutes": 20},
            {"title": "Research resources", "description": "Find the best learning resources, tools, and communities for your goal.", "base_minutes": 30},
            {"title": "Create a learning plan", "description": "Outline a daily learning or practice schedule.", "base_minutes": 20},
            {"title": "First practice session", "description": "Start with the basics — practice the fundamentals of your chosen skill.", "base_minutes": 30},
            {"title": "Find a mentor or guide", "description": "Identify someone experienced who can guide your journey, or find a course.", "base_minutes": 20},
            {"title": "Set up your environment", "description": "Prepare your workspace and gather materials needed for practice.", "base_minutes": 15},
            {"title": "Learn core concepts", "description": "Study the foundational concepts or theory behind your goal.", "base_minutes": 30},
            {"title": "Daily practice routine", "description": "Establish a consistent daily practice routine.", "base_minutes": 25},
            {"title": "Track your starting point", "description": "Document where you are today so you can measure progress later.", "base_minutes": 15},
            {"title": "Join a community", "description": "Find an online or local community of people with similar goals.", "base_minutes": 15},
            {"title": "Watch tutorial content", "description": "Watch instructional videos or tutorials related to your goal.", "base_minutes": 30},
        ],
        "development": [
            {"title": "Focused practice session", "description": "Dedicate focused time to deliberate practice on your skill.", "base_minutes": 40},
            {"title": "Learn intermediate concepts", "description": "Move beyond basics and study intermediate-level material.", "base_minutes": 35},
            {"title": "Apply what you've learned", "description": "Use your knowledge in a practical exercise or mini-project.", "base_minutes": 35},
            {"title": "Get feedback", "description": "Share your work with someone and ask for constructive feedback.", "base_minutes": 20},
            {"title": "Review and adjust", "description": "Review your progress and adjust your approach if needed.", "base_minutes": 20},
            {"title": "Challenge yourself", "description": "Try something slightly beyond your comfort zone.", "base_minutes": 30},
            {"title": "Teach what you know", "description": "Explain what you've learned to someone else to deepen understanding.", "base_minutes": 25},
            {"title": "Deep-dive session", "description": "Spend extended time working deeply on one aspect of your skill.", "base_minutes": 45},
            {"title": "Cross-reference learning", "description": "Study your topic from a different angle or source.", "base_minutes": 25},
            {"title": "Build a small project", "description": "Create something that demonstrates your growing capability.", "base_minutes": 40},
            {"title": "Consistency check", "description": "Reflect on your consistency and find ways to stay motivated.", "base_minutes": 15},
            {"title": "Advanced tutorial", "description": "Follow an advanced tutorial or course module.", "base_minutes": 35},
        ],
        "improvement": [
            {"title": "Intensive practice", "description": "Push yourself with a longer, more challenging practice session.", "base_minutes": 45},
            {"title": "Master a difficult concept", "description": "Focus on the hardest part of your skill and work through it.", "base_minutes": 40},
            {"title": "Create a portfolio piece", "description": "Build something you're proud of that showcases your skill.", "base_minutes": 50},
            {"title": "Peer learning", "description": "Learn from or practice with someone at a similar level.", "base_minutes": 30},
            {"title": "Timed challenge", "description": "Complete a task under time pressure to build fluency.", "base_minutes": 30},
            {"title": "Seek expert feedback", "description": "Get detailed feedback from someone more experienced.", "base_minutes": 25},
            {"title": "Advanced problem-solving", "description": "Tackle complex challenges that require combining multiple skills.", "base_minutes": 45},
            {"title": "Innovation session", "description": "Try a creative or unconventional approach to your practice.", "base_minutes": 35},
            {"title": "Review and refine", "description": "Polish your past work and improve it with your new skills.", "base_minutes": 30},
            {"title": "Stress test your skills", "description": "Put your skills to the test in a realistic scenario.", "base_minutes": 35},
        ],
        "evaluation": [
            {"title": "Final skills assessment", "description": "Evaluate your skill level and compare to your Day 1 assessment.", "base_minutes": 25},
            {"title": "Compile your best work", "description": "Gather your best outputs from the month into a showcase.", "base_minutes": 25},
            {"title": "30-day reflection", "description": "Journal about your journey: wins, struggles, and key learnings.", "base_minutes": 20},
            {"title": "Identify next challenges", "description": "Define the next set of goals to continue your growth.", "base_minutes": 20},
            {"title": "Share your progress", "description": "Show your progress to someone who can appreciate your growth.", "base_minutes": 15},
            {"title": "Create a continuation plan", "description": "Plan your next 30 days of practice and growth.", "base_minutes": 25},
            {"title": "Advanced challenge", "description": "Attempt the most difficult challenge you can in your domain.", "base_minutes": 40},
            {"title": "Celebrate your growth", "description": "Acknowledge how far you've come and celebrate your dedication.", "base_minutes": 10},
        ],
    },
}

# Daily themes per phase per category
DAILY_THEMES: Dict[str, Dict[str, List[str]]] = {
    "academic": {
        "foundation": [
            "Knowledge Assessment", "Goal Setting & Planning", "Fundamental Review",
            "Core Concepts Deep Dive", "Active Study Techniques", "Resource Organization",
            "Foundation Checkpoint"
        ],
        "development": [
            "Intermediate Concepts", "Practice & Application", "Concept Mastery",
            "Problem-Solving Skills", "Knowledge Integration", "Study Optimization",
            "Speed & Accuracy", "Development Checkpoint"
        ],
        "improvement": [
            "Advanced Problem-Solving", "Mock Testing", "Weak Area Focus",
            "Complex Applications", "Exam Strategies", "Performance Under Pressure",
            "Comprehensive Review", "Improvement Checkpoint"
        ],
        "evaluation": [
            "Full Comprehensive Review", "Final Assessment", "Gap Analysis",
            "Knowledge Synthesis", "Future Planning", "Reflection & Growth",
            "Celebrating Achievement"
        ],
    },
    "health": {
        "foundation": [
            "Health Baseline", "Goal Setting", "Movement Basics",
            "Nutrition Awareness", "Sleep Optimization", "Consistency Building",
            "Foundation Review"
        ],
        "development": [
            "Increasing Intensity", "Strength Building", "Nutritional Balance",
            "Cardio Development", "Flexibility Focus", "Recovery Techniques",
            "Active Lifestyle", "Development Review"
        ],
        "improvement": [
            "Pushing Limits", "Full-Body Training", "Advanced Nutrition",
            "Endurance Building", "Mind-Body Connection", "Performance Focus",
            "Holistic Health", "Improvement Review"
        ],
        "evaluation": [
            "Fitness Testing", "Progress Measurement", "Habit Reflection",
            "Personal Bests", "Health Planning", "Lifestyle Integration",
            "Celebrating Wellness"
        ],
    },
    "social": {
        "foundation": [
            "Self-Awareness", "Communication Goals", "Conversation Starters",
            "Listening Skills", "Body Language", "Building Rapport",
            "Foundation Review"
        ],
        "development": [
            "Deeper Connections", "Storytelling", "Networking Skills",
            "Difficult Conversations", "Public Expression", "Empathy Building",
            "Community Engagement", "Development Review"
        ],
        "improvement": [
            "Leadership Communication", "Advanced Networking", "Group Dynamics",
            "Assertiveness", "Teaching & Mentoring", "Cross-Cultural Skills",
            "Confidence Building", "Improvement Review"
        ],
        "evaluation": [
            "Skills Assessment", "Relationship Review", "Growth Reflection",
            "Gratitude & Appreciation", "Future Goals", "Social Leadership",
            "Celebrating Connections"
        ],
    },
    "content": {
        "foundation": [
            "Content Audit", "Niche Definition", "Audience Research",
            "Ideation Sprint", "Tool Setup", "First Creation",
            "Foundation Review"
        ],
        "development": [
            "Scripting & Planning", "Recording Skills", "Editing Excellence",
            "Publishing Workflow", "Audience Engagement", "Analytics Basics",
            "Collaboration", "Development Review"
        ],
        "improvement": [
            "Advanced Editing", "Storytelling Mastery", "Content Strategy",
            "Series Building", "Platform Growth", "Quality Focus",
            "Professional Skills", "Improvement Review"
        ],
        "evaluation": [
            "Performance Analysis", "Growth Metrics", "Portfolio Building",
            "Creative Reflection", "Strategy Planning", "Audience Connection",
            "Celebrating Creation"
        ],
    },
    "spirituality": {
        "foundation": [
            "Inner Reflection", "Setting Intentions", "Meditation Basics",
            "Gratitude Practice", "Mindful Breathing", "Digital Boundaries",
            "Foundation Review"
        ],
        "development": [
            "Deepening Practice", "Journaling Depths", "Loving-Kindness",
            "Mindful Movement", "Values Exploration", "Forgiveness Work",
            "Creative Expression", "Development Review"
        ],
        "improvement": [
            "Extended Practice", "Shadow Work", "Service & Compassion",
            "Nature Connection", "Philosophical Study", "Emotional Mastery",
            "Ritual Creation", "Improvement Review"
        ],
        "evaluation": [
            "Spiritual Reflection", "Inner Peace Assessment", "Gratitude Review",
            "Deep Meditation", "Future Aspirations", "Sharing Wisdom",
            "Celebrating Growth"
        ],
    },
    "custom": {
        "foundation": [
            "Starting Point Assessment", "Goal Definition", "Resource Gathering",
            "Learning Plan", "First Steps", "Environment Setup",
            "Foundation Review"
        ],
        "development": [
            "Building Skills", "Deliberate Practice", "Applied Learning",
            "Feedback Cycle", "Deeper Understanding", "Challenge Yourself",
            "Teaching Others", "Development Review"
        ],
        "improvement": [
            "Intensive Practice", "Complex Challenges", "Portfolio Building",
            "Peer Learning", "Performance Testing", "Creative Application",
            "Refinement", "Improvement Review"
        ],
        "evaluation": [
            "Final Assessment", "Best Work Review", "Journey Reflection",
            "Next Steps Planning", "Sharing Progress", "Continuation Plan",
            "Celebrating Achievement"
        ],
    },
}


class RoadmapGenerator:
    """
    Generates a 30-day personalized roadmap based on category, goal,
    skill level, and preferences.

    Designed to be modular — an LLM API can replace generate() later.
    """

    PHASES = [
        {"name": "Foundation", "start": 1, "end": 7, "key": "foundation"},
        {"name": "Development", "start": 8, "end": 15, "key": "development"},
        {"name": "Improvement", "start": 16, "end": 23, "key": "improvement"},
        {"name": "Evaluation", "start": 24, "end": 30, "key": "evaluation"},
    ]

    def __init__(self, category: str, title: str, goal_description: str,
                 current_level: str = 'beginner', desired_outcome: str = '',
                 daily_available_minutes: int = 60, difficulty: str = 'gradual'):
        self.category = category.lower() if category else 'custom'
        if self.category not in ACTIVITY_POOLS:
            self.category = 'custom'
        self.title = title
        self.goal_description = goal_description or ''
        self.current_level = current_level or 'beginner'
        self.desired_outcome = desired_outcome or ''
        self.daily_available_minutes = max(15, min(daily_available_minutes or 60, 480))
        self.difficulty = difficulty or 'gradual'

    def _get_time_multiplier(self) -> float:
        """Scale task durations based on available time."""
        base_minutes = 60
        return self.daily_available_minutes / base_minutes

    def _get_difficulty_multiplier(self) -> float:
        """Adjust number and difficulty of tasks based on preference."""
        return {'gradual': 0.8, 'moderate': 1.0, 'intense': 1.3}.get(self.difficulty, 1.0)

    def _get_tasks_per_day(self, phase_key: str) -> int:
        """Get number of tasks per day based on difficulty and phase."""
        base = {'foundation': 3, 'development': 4, 'improvement': 4, 'evaluation': 3}
        count = base.get(phase_key, 3)
        diff_mult = self._get_difficulty_multiplier()
        adjusted = round(count * diff_mult)
        return max(2, min(adjusted, 6))

    def _select_activities(self, phase_key: str, count: int,
                           used_titles: set) -> List[Dict[str, Any]]:
        """Select activities for a day, avoiding repetition where possible."""
        pool = ACTIVITY_POOLS[self.category][phase_key]
        time_mult = self._get_time_multiplier()

        # Prefer activities not yet used
        available = [a for a in pool if a['title'] not in used_titles]
        if len(available) < count:
            available = pool.copy()

        random.shuffle(available)
        selected = available[:count]

        tasks = []
        target = self.goal_description.strip() or self.title
        outcome = self.desired_outcome.strip()
        for activity in selected:
            estimated = max(5, round(activity['base_minutes'] * time_mult))
            description = activity['description']
            # Connect reusable category templates to the user's stated objective
            # and starting point while keeping generation fully offline.
            level_guidance = {
                'beginner': 'Keep the first attempt simple and focus on understanding the basics.',
                'intermediate': 'Work independently first, then note where you need a reference.',
                'advanced': 'Use a demanding example and look for a more efficient or nuanced approach.',
            }.get(self.current_level, 'Start at a comfortable level and adjust as you learn.')
            goal_context = f" Apply this directly to your goal: {target}."
            outcome_context = f" Keep your desired outcome in view: {outcome}." if outcome else ''
            tasks.append({
                'title': activity['title'],
                'description': f"{description}{goal_context}{outcome_context} {level_guidance}",
                'estimated_minutes': estimated,
            })
            used_titles.add(activity['title'])

        return tasks

    def _get_theme(self, phase_key: str, day_in_phase: int) -> str:
        """Get the theme for a specific day within a phase."""
        themes = DAILY_THEMES.get(self.category, DAILY_THEMES['custom'])
        phase_themes = themes.get(phase_key, themes['foundation'])
        idx = min(day_in_phase, len(phase_themes) - 1)
        return phase_themes[idx]

    def generate(self) -> List[Dict[str, Any]]:
        """
        Generate a complete 30-day roadmap.

        Returns a list of 30 day plans, each containing:
        - day_number (1-30)
        - theme
        - phase_name
        - tasks (list of task dicts with title, description, estimated_minutes)
        """
        roadmap = []
        used_titles: set = set()

        for phase in self.PHASES:
            phase_name = phase['name']
            phase_key = phase['key']
            start_day = phase['start']
            end_day = phase['end']

            for day_num in range(start_day, end_day + 1):
                day_in_phase = day_num - start_day
                theme = self._get_theme(phase_key, day_in_phase)
                tasks_count = self._get_tasks_per_day(phase_key)
                tasks = self._select_activities(phase_key, tasks_count, used_titles)

                # Ensure total estimated time is reasonable
                total_time = sum(t['estimated_minutes'] for t in tasks)
                if total_time > self.daily_available_minutes * 1.2:
                    scale = self.daily_available_minutes / total_time
                    for t in tasks:
                        t['estimated_minutes'] = max(5, round(t['estimated_minutes'] * scale))

                roadmap.append({
                    'day_number': day_num,
                    'theme': theme,
                    'phase_name': phase_name,
                    'tasks': tasks,
                })

        assert len(roadmap) == 30, f"Expected 30 days, got {len(roadmap)}"
        return roadmap
