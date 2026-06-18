import { motion } from 'framer-motion'

/**
 * Glassmorphism card — the base surface of the Aegean Future UI.
 * tone: 'plain' | 'lav' | 'aegean' | 'success' | 'warn'
 * interactive: adds hover lift + keyboard focus + button semantics when onClick is given.
 */
export default function FuturisticCard({
  children,
  tone = 'plain',
  pad,
  interactive = false,
  onClick,
  className = '',
  delay = 0,
  as = 'div',
  animated = false,
  ...rest
}) {
  const toneClass = tone && tone !== 'plain' ? ` tone-${tone}` : ''
  const padClass = pad ? ` pad-${pad}` : ''
  const isInteractive = interactive || typeof onClick === 'function'
  const Comp = motion[as] || motion.div
  const animationProps = animated
    ? {
        initial: { opacity: 0, y: 6 },
        animate: { opacity: 1, y: 0 },
        transition: { duration: 0.14, delay, ease: [0.22, 1, 0.36, 1] },
      }
    : {}

  return (
    <Comp
      className={`fcard${toneClass}${padClass}${isInteractive ? ' is-interactive' : ''} ${className}`}
      onClick={onClick}
      {...animationProps}
      {...(isInteractive
        ? {
            role: 'button',
            tabIndex: 0,
            onKeyDown: (e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault()
                onClick?.(e)
              }
            },
          }
        : {})}
      {...rest}
    >
      {children}
    </Comp>
  )
}
