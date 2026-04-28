import { createRouter, createWebHistory } from 'vue-router'

const routes = [
    {
        path: '/',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard/index.vue'),
        meta: { title: '仪表盘' }
    },
    {
        path: '/sessions',
        name: 'Sessions',
        component: () => import('@/views/Sessions/index.vue'),
        meta: { title: '会话管理' }
    },
    {
        path: '/sessions/:id',
        name: 'SessionDetail',
        component: () => import('@/views/Sessions/detail.vue'),
        meta: { title: '会话详情' }
    },
    {
        path: '/skills',
        name: 'Skills',
        component: () => import('@/views/Skills/index.vue'),
        meta: { title: '技能管理' }
    },
    {
        path: '/skills/new',
        name: 'SkillNew',
        component: () => import('@/views/Skills/edit.vue'),
        meta: { title: '新建技能' }
    },
    {
        path: '/skills/:id',
        name: 'SkillEdit',
        component: () => import('@/views/Skills/edit.vue'),
        meta: { title: '编辑技能' }
    },
    {
        path: '/configs',
        name: 'Configs',
        component: () => import('@/views/Configs/index.vue'),
        meta: { title: '配置管理' }
    },
    {
        path: '/configs/edit',
        name: 'ConfigEdit',
        component: () => import('@/views/Configs/edit.vue'),
        meta: { title: '编辑配置' }
    },
    {
        path: '/settings',
        name: 'Settings',
        component: () => import('@/views/Settings/index.vue'),
        redirect: '/settings/general',
        meta: { title: '系统设置' },
        children: [
            {
                path: 'general',
                name: 'SettingsGeneral',
                component: () => import('@/views/Settings/general.vue'),
                meta: { title: '通用设置' }
            },
            {
                path: 'backup',
                name: 'SettingsBackup',
                component: () => import('@/views/Settings/backup.vue'),
                meta: { title: '备份管理' }
            },
            {
                path: 'logs',
                name: 'SettingsLogs',
                component: () => import('@/views/Settings/logs.vue'),
                meta: { title: '日志查看' }
            },
            {
                path: 'about',
                name: 'SettingsAbout',
                component: () => import('@/views/Settings/about.vue'),
                meta: { title: '关于' }
            }
        ]
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

router.beforeEach((to, _from, next) => {
    document.title = to.meta.title ? `${to.meta.title} - Hermes Dashboard` : 'Hermes Dashboard'
    next()
})

export default router
