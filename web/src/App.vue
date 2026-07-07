<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { createTask, listTasks } from './api'
import type { AgentTask } from './types'

const domains = [
  { label: 'B2B 贸易供应链', value: 'b2b_trade' },
  { label: '电商零售', value: 'ecommerce' },
]

const taskTypes = [
  { label: '经营分析', value: 'market_analysis' },
  { label: '风险检查', value: 'risk_check' },
  { label: '报告生成', value: 'report_generate' },
]

const domain = ref('b2b_trade')
const taskType = ref('market_analysis')
const question = ref('最近 12 个月 GMV 和净收入趋势如何？')
const tasks = ref<AgentTask[]>([])
const loading = ref(false)
const error = ref('')

const latestTask = computed(() => tasks.value[0])

async function refreshTasks() {
  tasks.value = await listTasks()
}

async function submitTask() {
  error.value = ''
  loading.value = true
  try {
    await createTask({
      domain: domain.value,
      question: question.value,
      taskType: taskType.value,
    })
    await refreshTasks()
  } catch (err) {
    error.value = err instanceof Error ? err.message : '任务提交失败'
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    await refreshTasks()
  } catch (err) {
    error.value = err instanceof Error ? err.message : '无法连接后端'
  }
})
</script>

<template>
  <main class="shell">
    <section class="hero">
      <div>
        <p class="eyebrow">TradeDataAgent</p>
        <h1>交易数据分析 Agent 工作台</h1>
        <p class="subtitle">Vue3 + TypeScript 负责结构化展示，Java 承接入口请求，Python Agent 执行分析任务。</p>
      </div>
      <div class="status-panel">
        <span class="status-dot"></span>
        <span>架构骨架已就绪</span>
      </div>
    </section>

    <section class="workspace">
      <form class="task-form" @submit.prevent="submitTask">
        <div class="field-grid">
          <label>
            <span>业务域</span>
            <select v-model="domain">
              <option v-for="item in domains" :key="item.value" :value="item.value">{{ item.label }}</option>
            </select>
          </label>

          <label>
            <span>任务类型</span>
            <select v-model="taskType">
              <option v-for="item in taskTypes" :key="item.value" :value="item.value">{{ item.label }}</option>
            </select>
          </label>
        </div>

        <label>
          <span>分析问题</span>
          <textarea v-model="question" rows="5" />
        </label>

        <div class="actions">
          <button type="submit" :disabled="loading || !question.trim()">
            {{ loading ? '提交中' : '提交分析任务' }}
          </button>
          <button class="secondary" type="button" @click="refreshTasks">刷新状态</button>
        </div>

        <p v-if="error" class="error">{{ error }}</p>
      </form>

      <aside class="result-panel">
        <div class="panel-header">
          <h2>最新任务</h2>
          <span v-if="latestTask" class="badge">{{ latestTask.status }}</span>
        </div>

        <div v-if="latestTask" class="task-detail">
          <p class="task-id">{{ latestTask.taskId }}</p>
          <p>{{ latestTask.question }}</p>
          <div v-if="latestTask.result" class="result-box">
            <strong>{{ latestTask.result.summary }}</strong>
            <ul v-if="latestTask.result.suggestions?.length">
              <li v-for="item in latestTask.result.suggestions" :key="item">{{ item }}</li>
            </ul>
          </div>
        </div>
        <p v-else class="empty">暂无任务，提交一个分析问题开始。</p>
      </aside>
    </section>

    <section class="task-list">
      <div class="panel-header">
        <h2>任务列表</h2>
        <span>{{ tasks.length }} 条</span>
      </div>

      <div class="table">
        <div class="row head">
          <span>状态</span>
          <span>业务域</span>
          <span>问题</span>
          <span>更新时间</span>
        </div>
        <div v-for="task in tasks" :key="task.taskId" class="row">
          <span class="badge">{{ task.status }}</span>
          <span>{{ task.domain }}</span>
          <span>{{ task.question }}</span>
          <span>{{ new Date(task.updatedAt).toLocaleString() }}</span>
        </div>
      </div>
    </section>
  </main>
</template>
