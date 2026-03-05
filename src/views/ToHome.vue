<script setup lang="ts">
import Aside from '@/components/HomeComponents/appAside.vue'
import Header from '@/components/HomeComponents/appHeader.vue'

</script>

<template>
  <div class="common-layout">
    <el-container>
      <Aside></Aside>
      <el-container class="header-and-main">
        <Header></Header>
        <el-main style="padding-top: 0;padding-left: 0;">
          <el-scrollbar>
            <router-view v-slot="{ Component, route }">
              <transition :name="route.meta.transition as string || 'fade'">
                <component :is="Component" />
              </transition>
            </router-view>
          </el-scrollbar>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<style scoped>
.header-and-main {
  flex-direction: column;
  height: 100vh;
 
}

.el-main {
  background-color: #f5f3f3;
  padding-right: 0;
  padding-top: 10px;
  padding-left: 10px;
  padding-bottom: 0;
}
</style>