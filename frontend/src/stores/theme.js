import { defineStore } from 'pinia'

// 主题配置
const themes = {
  theme1: {
    name: '清新自然',
    primaryColor: '#67C23A',
    backgroundColor: '#f0f9ff',
    backgroundImage: 'bg-theme1.jpg',
    musicFile: 'music-theme1.mp3'
  },
  theme2: {
    name: '科技蓝调',
    primaryColor: '#409EFF',
    backgroundColor: '#1a1a2e',
    backgroundImage: 'bg-theme2.jpg',
    musicFile: 'music-theme2.mp3'
  },
  theme3: {
    name: '温暖夜色',
    primaryColor: '#E6A23C',
    backgroundColor: '#2c2c3e',
    backgroundImage: 'bg-theme3.jpg',
    musicFile: 'music-theme3.mp3'
  }
}

export const useThemeStore = defineStore('theme', {
  state: () => ({
    currentTheme: localStorage.getItem('theme') || 'theme1',
    musicEnabled: localStorage.getItem('musicEnabled') === 'true',
    audioElement: null
  }),

  getters: {
    theme: (state) => themes[state.currentTheme],
    isMusicPlaying: (state) => state.audioElement && !state.audioElement.paused
  },

  actions: {
    // 切换主题
    switchTheme(themeName) {
      if (!themes[themeName]) return

      this.currentTheme = themeName
      localStorage.setItem('theme', themeName)
      
      // 应用主题样式
      this.applyTheme()
      
      // 切换背景音乐
      if (this.musicEnabled) {
        this.playMusic()
      }
    },

    // 应用主题样式
    applyTheme() {
      const theme = this.theme
      document.documentElement.style.setProperty('--primary-color', theme.primaryColor)
      document.documentElement.style.setProperty('--bg-color', theme.backgroundColor)
      
      // 设置背景图片
      try {
        const bgImage = require(`@/assets/images/${theme.backgroundImage}`)
        document.body.style.backgroundImage = `url(${bgImage})`
      } catch (e) {
        console.warn('背景图片未找到:', theme.backgroundImage)
        document.body.style.backgroundImage = 'none'
      }
    },

    // 播放音乐
    playMusic() {
      if (!this.musicEnabled) return

      try {
        // 停止当前音乐
        if (this.audioElement) {
          this.audioElement.pause()
        }

        // 创建新的音频元素
        const musicFile = require(`@/assets/music/${this.theme.musicFile}`)
        this.audioElement = new Audio(musicFile)
        this.audioElement.loop = true
        this.audioElement.volume = 0.3
        
        // 播放音乐
        this.audioElement.play().catch(err => {
          console.warn('音乐播放失败:', err)
        })
      } catch (e) {
        console.warn('音乐文件未找到:', this.theme.musicFile)
      }
    },

    // 停止音乐
    stopMusic() {
      if (this.audioElement) {
        this.audioElement.pause()
        this.audioElement.currentTime = 0
      }
    },

    // 切换音乐开关
    toggleMusic() {
      this.musicEnabled = !this.musicEnabled
      localStorage.setItem('musicEnabled', this.musicEnabled)

      if (this.musicEnabled) {
        this.playMusic()
      } else {
        this.stopMusic()
      }
    },

    // 初始化主题
    initTheme() {
      this.applyTheme()
      if (this.musicEnabled) {
        this.playMusic()
      }
    }
  }
})
