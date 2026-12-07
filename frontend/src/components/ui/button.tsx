import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "cn"
import { Slot } from "radix-ui"

// Variants follow docs/design.md "Components". Destructive text is dark (bg),
// never white: white on danger measures 2.79:1 and fails AA.
const buttonVariants = cva(
  "inline-flex min-h-11 min-w-11 shrink-0 select-none items-center justify-center gap-2 whitespace-nowrap rounded-full px-6 text-body font-semibold transition-colors disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-5",
  {
    variants: {
      variant: {
        primary: "bg-accent text-bg hover:bg-accent-hover",
        secondary: "bg-surface-raised text-text hover:opacity-90",
        destructive: "bg-danger text-bg hover:opacity-90",
      },
    },
    defaultVariants: {
      variant: "primary",
    },
  }
)

function Button({
  className,
  variant,
  asChild = false,
  ...props
}: React.ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean
  }) {
  const Comp = asChild ? Slot.Root : "button"

  return (
    <Comp
      data-slot="button"
      className={cn(buttonVariants({ variant, className }))}
      {...props}
    />
  )
}

export { Button, buttonVariants }
