<template>
  <div class="login-wrapper">
    <div class="login-card">
      <div class="login-header">
        <el-icon size="40" color="#409eff"><School /></el-icon>
        <h1 class="system-title">智能教学辅助系统</h1>
        <p class="subtitle">AI-Powered Education Platform</p>
      </div>

      <el-tabs v-model="activeTab" class="login-tabs">
        <!-- 登录 -->
        <el-tab-pane label="登录" name="login">
          <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules" @keyup.enter="handleLogin">
            <el-form-item prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="用户名 / 邮箱"
                size="large"
                :prefix-icon="User"
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="密码"
                size="large"
                show-password
                :prefix-icon="Lock"
              />
            </el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              class="login-btn"
              @click="handleLogin"
            >
              登 录
            </el-button>
          </el-form>
        </el-tab-pane>

        <!-- 注册 -->
        <el-tab-pane label="注册" name="register">
          <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules">
            <el-form-item prop="username">
              <el-input v-model="registerForm.username" placeholder="用户名" size="large" :prefix-icon="User" />
            </el-form-item>
            <el-form-item prop="email">
              <el-input v-model="registerForm.email" placeholder="邮箱" size="large" :prefix-icon="Message" />
            </el-form-item>
            <el-form-item prop="real_name">
              <el-input v-model="registerForm.real_name" placeholder="真实姓名" size="large" />
            </el-form-item>
            <el-form-item prop="role">
              <el-radio-group v-model="registerForm.role" class="role-radio">
                <el-radio-button value="student">我是学生</el-radio-button>
                <el-radio-button value="teacher">我是教师</el-radio-button>
              </el-radio-group>
            </el-form-item>
            <el-form-item prop="password">
              <el-input v-model="registerForm.password" type="password" placeholder="密码" size="large" show-password :prefix-icon="Lock" />
            </el-form-item>
            <el-button type="primary" size="large" :loading="loading" class="login-btn" @click="handleRegister">
              注 册
            </el-button>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, Message, School } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { authApi } from '@/api/auth'

const router    = useRouter()
const userStore = useUserStore()
const activeTab = ref('login')
const loading   = ref(false)

const loginForm = reactive({ username: '', password: '' })
const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, min: 6, message: '密码至少6位', trigger: 'blur' }],
}

const registerForm = reactive({
  username: '', email: '', real_name: '', password: '', role: 'student'
})
const registerRules = {
  username: [{ required: true, min: 3, message: '用户名至少3位', trigger: 'blur' }],
  email:    [{ required: true, type: 'email', message: '请输入有效邮箱', trigger: 'blur' }],
  password: [{ required: true, min: 6, message: '密码至少6位', trigger: 'blur' }],
  role:     [{ required: true, message: '请选择角色', trigger: 'change' }],
}

const loginFormRef    = ref()
const registerFormRef = ref()

async function handleLogin() {
  await loginFormRef.value?.validate()
  loading.value = true
  try {
    const u = await userStore.login(loginForm)
    ElMessage.success(`欢迎回来，${u.real_name || u.username}！`)
    router.push(u.role === 'teacher' ? '/teacher/dashboard' : '/student/home')
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  await registerFormRef.value?.validate()
  loading.value = true
  try {
    const res = await authApi.register(registerForm)
    const u = res.data.user
    localStorage.setItem('access_token',  res.data.access_token)
    localStorage.setItem('refresh_token', res.data.refresh_token)
    localStorage.setItem('user_role',     u.role)
    ElMessage.success('注册成功！')
    router.push(u.role === 'teacher' ? '/teacher/dashboard' : '/student/home')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrapper {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.login-card {
  width: 420px;
  background: white;
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.15);
}
.login-header { text-align: center; margin-bottom: 28px; }
.system-title { font-size: 22px; font-weight: 600; margin: 12px 0 4px; color: #303133; }
.subtitle { color: #909399; font-size: 13px; }
.login-tabs :deep(.el-tabs__header) { margin-bottom: 20px; }
.login-btn { width: 100%; margin-top: 8px; }
.role-radio { width: 100%; }
.role-radio :deep(.el-radio-button) { flex: 1; }
.role-radio :deep(.el-radio-button__inner) { width: 100%; }
</style>