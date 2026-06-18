import React, { createContext, useContext, useReducer, useEffect } from 'react'
import api from './api'

const AppContext = createContext(null)

const initialState = {
  backendStatus: { llm: null, llm_available: null, lm_studio: null, espeak_ng: null },
  vocabulary: {},
  alphabet: [],
  progress: null,
  currentCategory: 'greetings',
  settings: {
    llm_provider: 'lm_studio',
    lm_studio_url: 'http://localhost:1234',
    lm_studio_model: 'qwen3-14b',
    deepseek_base_url: 'https://api.deepseek.com',
    deepseek_model: 'deepseek-v4-pro',
    deepseek_api_key_configured: false,
    whisper_model_size: 'medium',
    kokoro_voice: 'af_heart',
  },
}

function reducer(state, action) {
  switch (action.type) {
    case 'SET_STATUS':
      return { ...state, backendStatus: action.payload }
    case 'SET_VOCABULARY':
      return { ...state, vocabulary: action.payload }
    case 'SET_ALPHABET':
      return { ...state, alphabet: action.payload }
    case 'SET_PROGRESS':
      return { ...state, progress: action.payload }
    case 'SET_CATEGORY':
      return { ...state, currentCategory: action.payload }
    case 'SET_SETTINGS':
      return { ...state, settings: { ...state.settings, ...action.payload } }
    default:
      return state
  }
}

export function AppProvider({ children }) {
  const [state, dispatch] = useReducer(reducer, initialState)

  useEffect(() => {
    // Check backend health
    api.health().then(s => dispatch({ type: 'SET_STATUS', payload: s })).catch(() => {})
    // Load vocabulary
    api.vocabulary().then(v => dispatch({ type: 'SET_VOCABULARY', payload: v })).catch(() => {})
    // Load alphabet
    api.alphabet().then(a => dispatch({ type: 'SET_ALPHABET', payload: a })).catch(() => {})
    // Load settings
    api.settings().then(s => dispatch({ type: 'SET_SETTINGS', payload: s })).catch(() => {})
  }, [])

  return (
    <AppContext.Provider value={{ state, dispatch }}>
      {children}
    </AppContext.Provider>
  )
}

export function useApp() {
  return useContext(AppContext)
}
