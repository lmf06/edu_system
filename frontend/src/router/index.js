import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', name: 'Login', component: () => import('@/views/LoginView.vue') },

  // 学生路由
  {
    path: '/student',
    meta: { requiresAuth: true, role: 'student' },
    children: [
      { path: 'home', name: 'StudentHome', component: () => import('@/views/student/HomeView.vue') },
      { path: 'courses', name: 'CourseList', component: () => import('@/views/student/CourseList.vue') },
      { path: 'submit/:id', name: 'SubmitWork', component: () => import('@/views/student/AssignmentSubmit.vue') },
    ]
  },

  // 教师路由
  {
    path: '/teacher',
    meta: { requiresAuth: true, role: 'teacher' },
    children: [
      { path: 'dashboard', name: 'TeacherDashboard', component: () => import('@/views/teacher/Dashboard.vue') },
      { path: 'courses', name: 'CourseManage', component: () => import('@/views/teacher/CourseManage.vue') },
      { path: 'grades', name: 'GradeManage', component: () => import('@/views/teacher/GradeManage.vue') },
    ]
  },

  { path: '/:pathMatch(.*)*', redirect: '/login' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  const role = localStorage.getItem('user_role')

  if (to.meta.requiresAuth) {
    if (!token) {
      next('/login')
    } else if (to.meta.role && to.meta.role !== role) {
      next(`/${role}/home`)
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router