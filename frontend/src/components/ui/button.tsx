import { cva, type VariantProps } from "class-variance-authority";
import type { ButtonHTMLAttributes } from "react";
import { cn } from "@/lib/utils";

const buttonStyles = cva("inline-flex items-center justify-center gap-2 rounded-md font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#ff6b5b] disabled:pointer-events-none disabled:opacity-50", {
  variants: {
    variant: {
      default: "bg-[#ff6b5b] text-white hover:bg-[#f35f51]",
      outline: "border border-[#dcd4c6] bg-transparent text-[#14213d] hover:border-[#ff6b5b]",
      ghost: "bg-transparent text-[#657087] hover:bg-[#f0eade]",
    },
    size: {
      default: "h-11 px-5 text-xs",
      sm: "h-9 px-3 text-[11px]",
      icon: "h-9 w-9 p-0",
    },
  },
  defaultVariants: { variant: "default", size: "default" },
});

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & VariantProps<typeof buttonStyles>;

export function Button({ className, variant, size, ...props }: ButtonProps) {
  return <button className={cn(buttonStyles({ variant, size }), className)} {...props} />;
}
