/*
Vue应用入口文件

该文件负责创建和配置Vue应用实例，注册各种插件，并将应用挂载到DOM上。
主要功能包括：
1. 导入必要的依赖和样式
2. 创建Vue应用实例
3. 初始化状态管理
4. 注册路由
5. 注册国际化插件
6. 注册UI组件库
7. 挂载应用到DOM
*/

// 导入全局样式
import './assets/main.css';

// 导入Vue核心函数
import { createApp } from 'vue';
// 导入状态管理库Pinia
import { createPinia } from 'pinia';
// 导入Element Plus UI组件库
import ElementPlus from 'element-plus';
// 导入Element Plus样式
import 'element-plus/dist/index.css';
// 导入根组件
import App from './App.vue';
// 导入路由配置
import router from './router';
// 导入国际化配置
import i18n from './i18n';

// 创建Vue应用实例
const app = createApp(App);
// 创建Pinia实例
const pinia = createPinia();

// 注册状态管理
app.use(pinia);
// 注册路由
app.use(router);
// 注册国际化
app.use(i18n);
// 注册Element Plus UI组件库
app.use(ElementPlus);

// 将应用挂载到DOM中的#app元素
app.mount('#app');
