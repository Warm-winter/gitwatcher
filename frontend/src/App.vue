<script setup>
// src/App.vue
import { RouterView } from 'vue-router'
</script>

<template>
  <RouterView />
</template>

<style>
/* 
  全局样式表
  这里的样式会应用到整个应用程序，因为 style 标签没有 'scoped' 属性。
*/

/* 
  重置 body 的默认外边距。
  这是非常常见的做法，可以防止在应用外层出现意外的空白，
  确保我们的布局（如 MainLayout.vue）能够 100% 占满视口高度。
*/
body {
  margin: 0;
  padding: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
</style>
