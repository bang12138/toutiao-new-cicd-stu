<template>
  <div class="auth-page">
    <van-nav-bar left-arrow fixed @click-left="onClickLeft" />

    <div class="auth-content">
      <div class="brand">
        <div class="brand-logo">
          <van-icon name="newspaper-o" size="28" />
        </div>
        <h1 class="brand-title">注册</h1>
        <p class="brand-subtitle">创建账号，收藏和记录你喜欢的内容</p>
      </div>

      <van-form @submit="onSubmit" class="auth-form">
        <div class="form-card card">
          <div class="field-row">
            <van-field
              v-model="username"
              name="username"
              placeholder="用户名"
              :border="false"
              autocomplete="username"
              :rules="[{ required: true, message: '请输入用户名' }]"
            />
          </div>
          <div class="field-row">
            <van-field
              v-model="password"
              type="password"
              name="password"
              placeholder="密码"
              :border="false"
              autocomplete="new-password"
              :rules="[{ required: true, message: '请输入密码' }]"
            />
          </div>
          <div class="field-row">
            <van-field
              v-model="confirmPassword"
              type="password"
              name="confirmPassword"
              placeholder="确认密码"
              :border="false"
              autocomplete="new-password"
              :rules="[
                { required: true, message: '请再次输入密码' },
                { validator: validatePassword, message: '两次密码不一致' }
              ]"
            />
          </div>
        </div>

        <div class="submit-wrap">
          <van-button
            round
            block
            type="primary"
            native-type="submit"
            :loading="submitting"
            loading-text="注册中..."
          >
            注册
          </van-button>
        </div>
      </van-form>

      <p class="switch-line">
        已有账号？<span @click="goToLogin">去登录</span>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { useUserStore } from '../store/user'

const router = useRouter()
const userStore = useUserStore()

const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const submitting = ref(false)

const validatePassword = () => password.value === confirmPassword.value

const onSubmit = async () => {
  if (submitting.value) return
  submitting.value = true
  try {
    const result = await userStore.register({
      username: username.value.trim(),
      password: password.value
    })
    if (result.success) {
      showToast(result.message || '注册成功')
      router.replace('/home')
    } else {
      showToast(result.message || '注册失败')
    }
  } finally {
    submitting.value = false
  }
}

const onClickLeft = () => {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.replace('/login')
  }
}

const goToLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  padding-top: 44px;
  background-color: var(--background-color);
  box-sizing: border-box;
}

.auth-content {
  padding: 36px 20px 24px;
}

.brand {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

@keyframes logo-in {
  0% {
    opacity: 0;
    transform: scale(0.6) rotate(-8deg);
  }
  100% {
    opacity: 1;
    transform: scale(1) rotate(0);
  }
}

.brand-logo {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 64px;
  height: 64px;
  border-radius: 18px;
  background: linear-gradient(135deg, #0a84ff, #007aff);
  color: #fff;
  box-shadow: 0 8px 20px rgba(0, 122, 255, 0.28);
  animation: logo-in 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) both;
}

.brand-title {
  margin: 22px 0 0;
  font-size: 30px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--text-color);
  animation: fade-up 0.45s cubic-bezier(0.22, 1, 0.36, 1) 70ms both;
}

.brand-subtitle {
  margin: 8px 0 0;
  font-size: 15px;
  color: var(--text-color-lighter);
  animation: fade-up 0.45s cubic-bezier(0.22, 1, 0.36, 1) 120ms both;
}

.auth-form {
  margin-top: 30px;
  animation: fade-up 0.45s cubic-bezier(0.22, 1, 0.36, 1) 170ms both;
}

.form-card {
  border-radius: 16px;
}

.field-row + .field-row {
  border-top: 1px solid var(--separator);
}

.field-row :deep(.van-field) {
  padding: 15px 16px;
  background: transparent;
}

.field-row :deep(.van-field__control) {
  font-size: 16px;
  color: var(--text-color);
}

.submit-wrap {
  margin-top: 24px;
}

.submit-wrap :deep(.van-button) {
  height: 50px;
  border: none;
  border-radius: 14px;
  font-size: 17px;
  font-weight: 600;
}

.switch-line {
  margin: 22px 0 0;
  text-align: center;
  font-size: 14px;
  color: var(--text-color-lighter);
  animation: fade-up 0.45s cubic-bezier(0.22, 1, 0.36, 1) 230ms both;
}

.switch-line span {
  color: var(--primary-color);
  font-weight: 500;
  cursor: pointer;
}
</style>
