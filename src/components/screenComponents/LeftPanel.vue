<template>
    <aside class="side-panel left-panel" :class="{ collapsed: isCollapsed }">
      <div class="panel-header">
        <span class="panel-title">
          <el-icon><OfficeBuilding /></el-icon>
          设备层级
        </span>
        <el-icon class="collapse-btn" @click="toggleCollapse">
          <ArrowLeft v-if="!isCollapsed" />
          <ArrowRight v-else />
        </el-icon>
      </div>
      
      <div class="tree-container" v-show="!isCollapsed">
        <el-input
          :model-value="filterText"
          @update:model-value="$emit('update:filterText', $event)"
          placeholder="搜索设备..."
          class="cyber-input"
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        
        <el-tree
          ref="treeRef"
          :data="data"
          :props="defaultProps"
          :filter-node-method="filterNode"
          node-key="id"
          highlight-current
          :current-node-key="selectedId"
          @node-click="$emit('nodeClick', $event)"
          class="cyber-tree"
        >
          <template #default="{ node, data }">
            <div class="tree-node" :class="{ 'is-device': data.deviceType }">
              <div class="node-glow"></div>
              <el-icon class="node-icon" :size="16">
                <OfficeBuilding v-if="data.level === 0" />
                <MapLocation v-else-if="!data.deviceType" />
                <Monitor v-if="data.deviceType === 'tn_device'" />
                <Camera v-if="data.deviceType === 'fe_device'" />
                <MostlyCloudy v-if="data.deviceType === 'wt_device'" />
                <Warning v-if="data.deviceType === 'yb_device'" />
              </el-icon>
              <span class="node-label" :title="node.label">{{ node.label }}</span>
              <span v-if="data.deviceType" class="device-badge" :class="data.deviceType">
                {{ deviceTypeLabel[data.deviceType] }}
              </span>
            </div>
          </template>
        </el-tree>
      </div>
    </aside>
  </template>
  
  <script setup lang="ts">
  import { ref, watch } from 'vue';
  import { 
    OfficeBuilding, MapLocation, Monitor, Camera, 
    MostlyCloudy, Warning, Search, ArrowLeft, ArrowRight 
  } from '@element-plus/icons-vue';
  
  const props = defineProps<{
    data: any[];
    filterText: string;
    selectedId?: string | number;
  }>();
  
  const emit = defineEmits(['update:filterText', 'nodeClick', 'collapse']);
  
  const isCollapsed = ref(false);
  const treeRef = ref<any>(null);
  
  const defaultProps = {
    children: 'children',
    label: 'name'
  };
  
  const deviceTypeLabel: Record<string, string> = {
    'tn_device': '天牛',
    'fe_device': '飞蛾',
    'wt_device': '气象',
    'yb_device': '测报灯'
  };
  
  const toggleCollapse = () => {
    isCollapsed.value = !isCollapsed.value;
    emit('collapse', isCollapsed.value);
  };
  
  const filterNode = (value: string, data: any) => {
    if (!value) return true;
    return data.name.includes(value);
  };
  
  watch(() => props.filterText, (val) => {
    treeRef.value?.filter(val);
  });
  </script>
  
  <style scoped lang="scss">
  .side-panel {
    width: 280px;
    background: rgba(17, 34, 64, 0.7);
    border: 1px solid rgba(0, 242, 255, 0.2);
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    transition: all 0.3s;
    overflow: hidden;
    
    &.collapsed {
      width: 48px;
      
      .panel-header {
        justify-content: center;
        padding: 12px 0;
        
        .panel-title { display: none; }
      }
    }
  
    .panel-header {
      padding: 16px;
      border-bottom: 1px solid rgba(0, 242, 255, 0.2);
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .panel-title {
        font-size: 14px;
        font-weight: 600;
        color: #00f2ff;
        display: flex;
        align-items: center;
        gap: 8px;
      }
  
      .collapse-btn {
        cursor: pointer;
        color: #8896b3;
        padding: 4px;
        border-radius: 4px;
        transition: all 0.3s;
        
        &:hover {
          color: #00f2ff;
          background: rgba(0, 242, 255, 0.1);
        }
      }
    }
  }
  
  .tree-container {
    flex: 1;
    padding: 12px;
    overflow-y: auto;
    
    .cyber-input {
      margin-bottom: 12px;
      
      :deep(.el-input__wrapper) {
        background: rgba(0,0,0,0.3);
        box-shadow: 0 0 0 1px rgba(0,242,255,0.3) inset;
        border-radius: 6px;
        
        &.is-focus {
          box-shadow: 0 0 0 1px #00f2ff inset;
        }
      }
    }
    
    .cyber-tree {
      background: transparent;
      
      :deep(.el-tree-node__content) {
        height: 40px;
        border-radius: 6px;
        margin-bottom: 4px;
        position: relative;
        overflow: hidden;
        
        &:hover {
          background: rgba(0, 242, 255, 0.1);
        }
        
        &.is-current {
          background: rgba(0, 242, 255, 0.2);
          border-left: 3px solid #00f2ff;
        }
      }
  
      .tree-node {
        display: flex;
        align-items: center;
        gap: 8px;
        width: 100%;
        position: relative;
        
        &.is-device {
          padding-left: 8px;
        }
  
        .node-glow {
          position: absolute;
          left: 0;
          top: 50%;
          transform: translateY(-50%);
          width: 4px;
          height: 0;
          background: #00f2ff;
          border-radius: 2px;
          transition: height 0.3s;
        }
  
        &:hover .node-glow {
          height: 60%;
        }
  
        .node-icon {
          color: #8896b3;
        }
  
        .node-label {
          flex: 1;
          font-size: 13px;
          color: #e6f1ff;
          overflow: hidden;
          text-overflow: ellipsis;
        }
  
        .device-badge {
          font-size: 10px;
          padding: 2px 6px;
          border-radius: 4px;
          background: rgba(0,0,0,0.3);
          
          &.tn_device { color: #409eff; border: 1px solid #409eff; }
          &.fe_device { color: #67c23a; border: 1px solid #67c23a; }
          &.wt_device { color: #e6a23c; border: 1px solid #e6a23c; }
          &.yb_device { color: #f56c6c; border: 1px solid #f56c6c; }
        }
      }
    }
  }
  </style>