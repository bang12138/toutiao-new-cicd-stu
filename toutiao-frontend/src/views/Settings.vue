<template>
  <div class="page settings-page">
    <van-nav-bar :title="$t('settings.title')" left-arrow fixed @click-left="onClickLeft" />

    <div class="card group anim-fade-up">
      <div class="row" @click="showThemePopup = true">
        <span class="label">{{ $t('settings.themeCustomization') }}</span>
        <span class="value">{{ currentThemeName }}</span>
        <van-icon name="arrow" />
      </div>
      <div class="row" @click="showLanguagePopup = true">
        <span class="label">{{ $t('settings.languageSettings') }}</span>
        <span class="value">{{ currentLanguageLabel }}</span>
        <van-icon name="arrow" />
      </div>
    </div>

    <div class="card group anim-fade-up" style="animation-delay: 60ms">
      <div class="row static">
        <span class="label">{{ $t('settings.aboutUs') }}</span>
        <span class="value">新闻资讯 v1.0.0</span>
      </div>
    </div>

    <van-popup v-model:show="showThemePopup" position="bottom" round class="sheet">
      <div class="sheet-title">{{ $t('settings.selectTheme') }}</div>
      <div class="option-list">
        <div
          v-for="theme in themeList"
          :key="theme.id"
          class="option"
          @click="changeTheme(theme.id)"
        >
          <span class="option-color" :style="{ backgroundColor: theme.primaryColor }"></span>
          <span class="option-label">{{ theme.name }}</span>
          <van-icon
            v-if="themeStore.getCurrentTheme === theme.id"
            name="success"
            class="option-check"
          />
        </div>
      </div>
    </van-popup>

    <van-popup v-model:show="showLanguagePopup" position="bottom" round class="sheet">
      <div class="sheet-title">{{ $t('settings.selectLanguage') }}</div>
      <div class="option-list">
        <div
          v-for="lang in languageOptions"
          :key="lang.value"
          class="option"
          @click="changeLanguage(lang.value)"
        >
          <span class="option-label">{{ lang.label }}</span>
          <van-icon
            v-if="languageStore.getCurrentLanguage === lang.value"
            name="success"
            class="option-check"
          />
        </div>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { useI18n } from 'vue-i18n'
import { useThemeStore } from '../store/theme'
import { useLanguageStore } from '../store/language'

const router = useRouter()
const themeStore = useThemeStore()
const languageStore = useLanguageStore()
const { t, locale } = useI18n()

const showThemePopup = ref(false)
const showLanguagePopup = ref(false)

const themeList = computed(() => themeStore.getAllThemes)
const currentThemeName = computed(() => themeStore.themes[themeStore.getCurrentTheme]?.name || '')

const languageOptions = [
  { label: '简体中文', value: 'zh-CN' },
  { label: 'English', value: 'en-US' }
]

const currentLanguageLabel = computed(
  () => languageOptions.find((item) => item.value === languageStore.getCurrentLanguage)?.label || ''
)

const onClickLeft = () => router.back()

const changeTheme = (themeId) => {
  themeStore.setTheme(themeId)
  showThemePopup.value = false
}

const changeLanguage = (lang) => {
  showLanguagePopup.value = false
  if (lang === languageStore.getCurrentLanguage) return
  languageStore.setLanguage(lang)
  locale.value = lang
  showToast(t('settings.languageChanged'))
}
</script>

<style scoped>
.settings-page {
  padding-bottom: calc(32px + var(--safe-area-inset-bottom));
}

.group {
  margin: 16px 16px 0;
}

.row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 16px;
  cursor: pointer;
}

.row + .row {
  border-top: 1px solid var(--separator);
}

.row.static {
  cursor: default;
}

.label {
  font-size: 16px;
  color: var(--text-color);
}

.value {
  margin-left: auto;
  font-size: 15px;
  color: var(--text-color-lighter);
}

.row > .van-icon {
  font-size: 16px;
  color: var(--text-color-lighter);
}
</style>
