// Single source of truth for routes + navigation, shared by App, Sidebar,
// CommandPalette, and the mobile tab bar.

export const NAV_GROUPS = [
  {
    label: 'Practice',
    items: [
      { to: '/',             icon: '☼', label: 'Today',        greek: 'Σήμερα' },
      { to: '/learn',        icon: '❖', label: 'Journey',      greek: 'Μονοπάτι' },
      { to: '/lab',          icon: '◉', label: 'Voice Studio', greek: 'Φωνή' },
      { to: '/conversation', icon: '✺', label: 'Conversation', greek: 'Συνομιλία' },
    ],
  },
  {
    label: 'Build',
    items: [
      { to: '/vocabulary', icon: 'Λ', label: 'Vocabulary', greek: 'Λέξεις' },
      { to: '/grammar',    icon: 'Ω', label: 'Grammar',    greek: 'Γραμματική' },
      { to: '/sentences',  icon: '❝', label: 'Sentences',  greek: 'Φράσεις' },
      { to: '/alphabet',   icon: 'Α', label: 'Alphabet',   greek: 'Αλφάβητο' },
    ],
  },
  {
    label: 'Immersion',
    items: [
      { to: '/songs', icon: '♪', label: 'Songs', greek: 'Τραγούδια' },
      { to: '/video', icon: '▷', label: 'Video', greek: 'Βίντεο' },
    ],
  },
  {
    label: 'Coach',
    items: [
      { to: '/tutor',     icon: '✦', label: 'AI Tutor', greek: 'Δάσκαλος' },
      { to: '/analytics', icon: '◴', label: 'Progress', greek: 'Πρόοδος' },
    ],
  },
]

export const ALL_ROUTES = NAV_GROUPS.flatMap((g) => g.items)

export const MOBILE_TABS = [
  { to: '/',             icon: '☼', label: 'Today' },
  { to: '/learn',        icon: '❖', label: 'Journey' },
  { to: '/lab',          icon: '◉', label: 'Voice' },
  { to: '/conversation', icon: '✺', label: 'Talk' },
  { to: '/analytics',    icon: '◴', label: 'Progress' },
]
