<template>
  <el-container class="main-layout">
    <!-- 侧边栏 -->
    <el-aside width="220px" class="sidebar">
      <div class="logo-area">
        <el-icon size="24" color="#409eff"><School /></el-icon>
        <span>教学平台</span>
      </div>
      <el-menu :router="true" default-active="/student/home" class="sidebar-menu">
        <el-menu-item index="/student/home">
          <el-icon><House /></el-icon><span>学习中心</span>
        </el-menu-item>
        <el-menu-item index="/student/courses">
          <el-icon><Reading /></el-icon><span>课程广场</span>
        </el-menu-item>
      </el-menu>
      <div class="user-info" @click="userStore.logout()">
        <el-avatar :src="userStore.user?.avatar" :size="36" />
        <div class="user-meta">
          <div class="name">{{ userStore.user?.real_name || userStore.user?.username }}</div>
          <div class="role-tag">学生</div>
        </div>
        <el-icon><SwitchButton /></el-icon>
      </div>
    </el-aside>

    <el-main class="main-content">
      <!-- 顶部欢迎区 -->
      <div class="welcome-banner">
        <div>
          <h2>你好，{{ userStore.user?.real_name || '同学' }} 👋</h2>
          <p>今日继续学习，进步一点点</p>
        </div>
        <el-button type="primary" @click="showAiChat = true">
          <el-icon><ChatDotRound /></el-icon>AI 问答助手
        </el-button>
      </div>

      <!-- 统计卡片 -->
      <el-row :gutter="16" class="stats-row">
        <el-col :span="8">
          <el-card class="stat-card" shadow="never">
            <div class="stat-num">{{ stats.enrolled }}</div>
            <div class="stat-label">已选课程</div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card class="stat-card" shadow="never">
            <div class="stat-num accent">{{ stats.pending }}</div>
            <div class="stat-label">待提交作业</div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card class="stat-card" shadow="never">
            <div class="stat-num green">{{ stats.graded }}</div>
            <div class="stat-label">已批改</div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 我的课程 -->
      <div class="section-title">
        <span>我的课程</span>
        <el-button link type="primary" @click="$router.push('/student/courses')">查看全部</el-button>
      </div>
      <el-row :gutter="16">
        <el-col v-for="course in myCourses" :key="course.id" :span="8">
          <el-card class="course-card" shadow="hover" @click="$router.push(`/student/courses`)">
            <img :src="course.cover_image || '/placeholder.jpg'" class="course-cover" />
            <div class="course-info">
              <div class="course-title">{{ course.title }}</div>
              <div class="course-meta">
                <el-tag size="small">{{ course.category || '通用' }}</el-tag>
                <span class="teacher-name">{{ course.teacher?.real_name }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="24" v-if="!myCourses.length">
          <el-empty description="还没有选修课程，去课程广场看看吧" />
        </el-col>
      </el-row>

      <!-- 待完成作业 -->
      <div class="section-title" style="margin-top:24px">
        <span>待完成作业</span>
      </div>
      <el-table :data="pendingAssignments" stripe>
        <el-table-column prop="title" label="作业名称" />
        <el-table-column label="所属课程" width="180">
          <template #default="{ row }">{{ row.course_title }}</template>
        </el-table-column>
        <el-table-column prop="due_date" label="截止时间" width="180">
          <template #default="{ row }">
            <el-tag :type="isOverdue(row.due_date) ? 'danger' : 'warning'" size="small">
              {{ formatDate(row.due_date) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="$router.push(`/student/submit/${row.id}`)">
              去提交
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-main>
  </el-container>

  <!-- AI 问答抽屉 -->
  <el-drawer v-model="showAiChat" title="AI 问答助手" direction="rtl" size="420px">
    <AiChat />
  </el-drawer>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { School, House, Reading, ChatDotRound, SwitchButton } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { coursesApi } from '@/api/courses'
import AiChat from '@/components/AiChat.vue'

const userStore          = useUserStore()
const myCourses          = ref([])
const pendingAssignments = ref([])
const showAiChat         = ref(false)
const stats              = ref({ enrolled: 0, pending: 0, graded: 0 })

onMounted(async () => {
  if (!userStore.user) await userStore.fetchProfile()
  const res = await coursesApi.myCourses()
  myCourses.value = res.data.slice(0, 6)
  stats.value.enrolled = res.data.length
})

function formatDate(d) {
  if (!d) return '无截止'
  return new Date(d).toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}
function isOverdue(d) {
  return d && new Date(d) < new Date()
}
</script>

<style scoped>
.main-layout { min-height: 100vh; }
.sidebar { background: #fff; border-right: 1px solid #f0f0f0; display: flex; flex-direction: column; }
.logo-area { padding: 20px; font-size: 16px; font-weight: 600; display: flex; align-items: center; gap: 8px; color: #409eff; }
.sidebar-menu { border: none; flex: 1; }
.user-info { padding: 16px; display: flex; align-items: center; gap: 10px; cursor: pointer; border-top: 1px solid #f0f0f0; }
.user-meta .name { font-size: 13px; font-weight: 500; }
.user-meta .role-tag { font-size: 11px; color: #909399; }
.main-content { background: #f8f9fc; padding: 24px; }
.welcome-banner { background: linear-gradient(135deg,#409eff,#79bbff); border-radius: 12px; padding: 20px 24px; color: white; display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.welcome-banner h2 { margin: 0 0 4px; font-size: 20px; }
.welcome-banner p  { margin: 0; opacity: 0.85; font-size: 13px; }
.stats-row { margin-bottom: 24px; }
.stat-card { text-align: center; padding: 8px 0; }
.stat-num  { font-size: 32px; font-weight: 700; color: #303133; }
.stat-num.accent { color: #e6a23c; }
.stat-num.green  { color: #67c23a; }
.stat-label { color: #909399; font-size: 13px; margin-top: 4px; }
.section-title { display: flex; justify-content: space-between; align-items: center; font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.course-card { cursor: pointer; overflow: hidden; }
.course-cover { width: 100%; height: 140px; object-fit: cover; display: block; margin: -20px -20px 12px; width: calc(100% + 40px); }
.course-title { font-weight: 500; margin-bottom: 8px; }
.course-meta  { display: flex; align-items: center; gap: 8px; }
.teacher-name { font-size: 12px; color: #909399; }
</style>