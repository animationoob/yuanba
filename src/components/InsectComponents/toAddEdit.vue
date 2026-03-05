<script lang="ts" setup></script>

<template>

    <div class="common-layout">
        <el-container class="container">
            <el-header class="header">
                <el-row style="margin-top: 15px;">
                    <el-col :span="12">
                        <slot name="nin"></slot>
                    </el-col>
                    <el-col :span="12" style="display: flex; justify-content: flex-end">
                        <slot name="cha"></slot>
                    </el-col>
                </el-row>
            </el-header>
            <el-main style="padding: 0;height: calc(100vh - 132px);">
                <el-container class="center">
                    <el-main style="margin-top: 0;padding-top:5px ;padding-bottom: 0;">
                        <slot name="info"></slot>
                    </el-main>
                </el-container>
            </el-main>
        </el-container>
    </div>
</template>

<style scoped>
.container {
    background-color: rgb(0, 0, 0, 0);
    width: 100%;
    height: 100%;
    animation: fadeIn 0.5s ease-in-out;

    .header {
        height: 60px;
        margin-top: 20px;
        margin-left: 2%;
        margin-right: 2%;
        margin-bottom: 0;
        width: 96%;
        background-color: white;
        box-shadow: 0 2px 4px 0 rgba(0, 0, 0, 0.1), 0 4px 8px 0 rgba(0, 0, 0, 0.2);
    }

    .center {
        position: relative;
        margin-top: 20px;
        margin-left: 2%;
        margin-right: 2%;
        padding-left: 10px;
        padding-top: 10px;
        padding-right: 10px;
        padding-bottom: 0;
        width: 96%;
        height: 72vh;
        background-color: white;
        box-shadow: 0 2px 4px 0 rgba(0, 0, 0, 0.1), 0 4px 8px 0 rgba(0, 0, 0, 0.3);
    }
}

@keyframes fadeIn {
    from {
        opacity: 0;
    }

    to {
        opacity: 1;
    }
}
</style>
