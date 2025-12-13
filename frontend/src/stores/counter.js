// frontend/src/stores/counter.js
// 计数器状态管理，使用Pinia组合式API
import { ref, computed } from 'vue' // 导入Vue响应式API
import { defineStore } from 'pinia' // 导入Pinia状态管理

/**
 * 计数器状态管理
 * 使用组合式API定义的Pinia store
 */
export const useCounterStore = defineStore('counter', () => {
  // 定义计数器状态
  const count = ref(0) // 初始值为0的响应式数据
  
  // 计算属性：返回计数器值的两倍
  const doubleCount = computed(() => count.value * 2)
  
  // 方法：增加计数器值
  function increment() {
    count.value++
  }

  // 暴露状态、计算属性和方法
  return { count, doubleCount, increment }
})
