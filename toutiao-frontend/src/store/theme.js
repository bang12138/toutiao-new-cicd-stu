import { defineStore } from 'pinia'

const THEMES = {
  light: {
    name: '浅色',
    primaryColor: '#007AFF',
    backgroundColor: '#F2F2F7',
    cardColor: '#FFFFFF',
    textColor: '#1C1C1E',
    textLight: '#6E6E73',
    textLighter: '#8E8E93',
    secondaryColor: '#E5E5EA',
    separator: 'rgba(60, 60, 67, 0.12)',
    fillColor: 'rgba(120, 120, 128, 0.12)',
    navBg: 'rgba(249, 249, 249, 0.82)',
    tabbarBg: 'rgba(255, 255, 255, 0.86)'
  },
  dark: {
    name: '深色',
    primaryColor: '#0A84FF',
    backgroundColor: '#000000',
    cardColor: '#1C1C1E',
    textColor: '#F5F5F7',
    textLight: '#AEAEB2',
    textLighter: '#8E8E93',
    secondaryColor: '#2C2C2E',
    separator: 'rgba(84, 84, 88, 0.65)',
    fillColor: 'rgba(120, 120, 128, 0.24)',
    navBg: 'rgba(28, 28, 30, 0.82)',
    tabbarBg: 'rgba(28, 28, 30, 0.86)'
  }
}

const savedTheme = localStorage.getItem('theme')

export const useThemeStore = defineStore('theme', {
  state: () => ({
    currentTheme: THEMES[savedTheme] ? savedTheme : 'light',
    themes: THEMES
  }),

  getters: {
    getCurrentTheme: (state) => state.currentTheme,
    getThemeConfig: (state) => state.themes[state.currentTheme],
    getAllThemes: (state) =>
      Object.keys(state.themes).map((id) => ({
        id,
        name: state.themes[id].name,
        primaryColor: state.themes[id].primaryColor
      }))
  },

  actions: {
    setTheme(themeName) {
      if (!this.themes[themeName]) return
      this.currentTheme = themeName
      localStorage.setItem('theme', themeName)
      this.applyTheme()
    },

    applyTheme() {
      const theme = this.getThemeConfig
      const root = document.documentElement.style
      root.setProperty('--primary-color', theme.primaryColor)
      root.setProperty('--background-color', theme.backgroundColor)
      root.setProperty('--card-color', theme.cardColor)
      root.setProperty('--text-color', theme.textColor)
      root.setProperty('--text-color-light', theme.textLight)
      root.setProperty('--text-color-lighter', theme.textLighter)
      root.setProperty('--secondary-color', theme.secondaryColor)
      root.setProperty('--separator', theme.separator)
      root.setProperty('--fill-color', theme.fillColor)
      root.setProperty('--nav-bg', theme.navBg)
      root.setProperty('--tabbar-bg', theme.tabbarBg)
      document.documentElement.setAttribute('data-theme', this.currentTheme)
    },

    initTheme() {
      this.applyTheme()
    }
  }
})
