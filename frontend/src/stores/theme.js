import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export const useThemeStore = defineStore('theme', () => {
    const theme = ref('light')

    const savedTheme = localStorage.getItem('theme')
    if (savedTheme) {
        theme.value = savedTheme
    } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
        theme.value = 'dark'
    }

    const isDark = ref(theme.value === 'dark')

    const applyTheme = (newTheme) => {
        const root = document.documentElement
        isDark.value = newTheme === 'dark'
        if (newTheme === 'dark') {
            root.classList.add('dark-theme')
        } else {
            root.classList.remove('dark-theme')
        }
    }

    const setTheme = (newTheme) => {
        theme.value = newTheme
        localStorage.setItem('theme', newTheme)
        applyTheme(newTheme)
    }

    const toggleTheme = () => {
        setTheme(theme.value === 'light' ? 'dark' : 'light')
    }

    applyTheme(theme.value)

    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
        if (!localStorage.getItem('theme')) {
            setTheme(e.matches ? 'dark' : 'light')
        }
    })

    return {
        theme,
        isDark,
        setTheme,
        toggleTheme
    }
})
