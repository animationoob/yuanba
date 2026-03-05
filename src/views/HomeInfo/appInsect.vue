<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue';
import { chunkArray } from '@/utils/utils'
import { Search, Refresh, Plus, Edit, Delete, View, Hide, CloseBold } from '@element-plus/icons-vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import toAddEdit from '@/components/InsectComponents/toAddEdit.vue'

const form = reactive({
    name: '七星瓢虫',
    info: '星瓢虫是一种常见的瓢虫，以其鲜艳的红色壳和七个黑点而闻名。它们是益虫，主要以蚜虫为食，对农业有益。七星瓢虫的成虫在越冬期间寿命较长，可达8-10个月。'
});
const rules = {
    name: [
        { required: true, message: '请输入昆虫名字', trigger: 'blur' }
    ],
    info: [
        { required: false, message: '请输入专家库信息', trigger: 'blur' }
    ]
};
const formRef = ref<any>(null);

// 提交表单的方法
const submitForm = () => {
    formRef.value.validate((valid: any) => {
        if (valid) {
            alert('表单验证通过');
            // 这里可以进行表单提交的操作
        } else {
            alert('表单验证失败');
            return false;
        }
    });
};


const input1 = ref()
const disabled = ref(true)
const isList = ref(false)
const chunkedArray = ref([]) //将总数据划分后的数据
const outData = ref<any>([]) // 每次输出的数据
const data = ref<any>([
    {
        id: 1,
        name: '七星瓢虫',
        info: '七星瓢虫是一种常见的瓢虫，以其鲜艳的红色壳和七个黑点而闻名。它们是益虫，主要以蚜虫为食，对农业有益。七星瓢虫的成虫在越冬期间寿命较长，可达8-10个月。',
        img: ''
    },
    {
        id: 2,
        name: '天牛',
        info: '',
        img: ''
    },
    {
        id: 3,
        name: '蝉',
        info: '',
        img: ''
    },
    {
        id: 4,
        name: '蝽象',
        info: '',
        img: ''
    },
    {
        id: 5,
        name: '蝗虫',
        info: '',
        img: ''
    },
    {
        id: 6,
        name: '蚱蜢',
        info: '',
        img: ''
    },
    {
        id: 7,
        name: '蜻蜓',
        info: '',
        img: ''
    },
    {
        id: 8,
        name: '蝴蝶',
        info: '',
        img: ''
    },
    {
        id: 9,
        name: '水黾',
        info: '',
        img: ''
    },
    {
        id: 10,
        name: '蚂蚁',
        info: '',
        img: ''
    },
    {
        id: 11,
        name: '蜜蜂',
        info: '',
        img: ''
    },
    {
        id: 12,
        name: '蚊子',
        info: '',
        img: ''
    },
]) // 从后端获取数据
const currentPage = ref(0)
const isAddEdit = ref({
    add: false,
    edit: false,
    view: false
})


onMounted(() => {

    chunkedArray.value = chunkArray(data.value, 8) as any;
    outData.value = chunkedArray.value[0] as any
})

const changeList = () => {
    isList.value = !isList.value
}

const handlePageChange = (newPage: any) => {
    currentPage.value = newPage - 1
    outData.value = chunkedArray.value[newPage - 1]
}

const handleEdit = (parmas: any, event: any) => {
    event.stopPropagation(); // 阻止事件冒泡
    console.log(parmas);
    isAddEdit.value.edit = true

}

const handleDelete = (parmas: any, event: any) => {
    event.stopPropagation();// 阻止事件冒泡
    ElMessageBox.confirm(
        '你确定要删除选中的这条数据吗？',
        '系统提示',
        {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning',
        }
    )
        .then(() => {
            ElMessage({
                type: 'success',
                message: '删除成功！',
            })
        })
        .catch(() => {

        })
}

const handleAdd = () => {
    isAddEdit.value.add = true
}

const handleView = (parmas: any) => {
    console.log(parmas);
    isAddEdit.value.view = true
}

const toClose = () => {
    isAddEdit.value.add = false,
        isAddEdit.value.edit = false,
        isAddEdit.value.view = false
}



</script>

<template>
    <div class="common-layout" style="background-color: rgb(236, 236, 236)">
        <toAddEdit v-if="isAddEdit.add || isAddEdit.edit || isAddEdit.view">
            <template #nin>
                <span v-if="isAddEdit.add"><strong>添加专家库</strong></span>
                <span v-if="isAddEdit.edit"><strong>修改专家库</strong></span>
                <span v-if="isAddEdit.view"><strong>查看专家库</strong></span>
            </template>
            <template #cha>
                <el-icon style="cursor: pointer;" @click="toClose">
                    <CloseBold />
                </el-icon>
            </template>
            <template #info>
                <el-form :model="form" :rules="rules" ref="formRef">
                    <el-form-item label="昆虫名字" prop="insectName">
                        <el-input v-model="form.name" autocomplete="off"
                            :readonly="!isAddEdit.add && !isAddEdit.edit"></el-input>
                    </el-form-item>
                    <el-form-item label="专家库信息">
                        <el-input type="textarea" v-model="form.info" :autosize="{ minRows: 4, maxRows: 6 }"
                            autocomplete="off" placeholder="选填"
                            :readonly="!isAddEdit.add && !isAddEdit.edit"></el-input>
                    </el-form-item>
                    <el-form-item label="昆虫图片">
                        <el-upload action="#" list-type="picture-card" :auto-upload="false">
                            <el-icon>
                                <Plus />
                            </el-icon>

                            <template #file="{ file }">
                                <div>
                                    <img class="el-upload-list__item-thumbnail" :src="file.url" alt="" />
                                    <span class="el-upload-list__item-actions">
                                        <span class="el-upload-list__item-preview"
                                            @click="handlePictureCardPreview(file)">
                                            <el-icon><zoom-in /></el-icon>
                                        </span>
                                        <span v-if="!disabled" class="el-upload-list__item-delete"
                                            @click="handleDownload(file)">
                                            <el-icon>
                                                <Download />
                                            </el-icon>
                                        </span>
                                        <span v-if="!disabled" class="el-upload-list__item-delete"
                                            @click="handleRemove(file)">
                                            <el-icon>
                                                <Delete />
                                            </el-icon>
                                        </span>
                                    </span>
                                </div>
                            </template>
                        </el-upload>
                    </el-form-item>
                </el-form>
                <el-button v-show="isAddEdit.add || isAddEdit.edit"
                    style="position: absolute;bottom: 20px;right: 120px;" type="primary"
                    @click="submitForm">确定</el-button>
                <el-button v-show="isAddEdit.add || isAddEdit.edit" style="position: absolute;bottom: 20px;right: 40px;"
                    type="success" @click="toClose">取消</el-button>

            </template>
        </toAddEdit>
        <el-container v-show="!isAddEdit.add && !isAddEdit.edit && !isAddEdit.view">
            <el-header class="header">
                <span>虫子标题：</span>
                <el-input v-model="input1" style="width: 240px" placeholder="" />
                <el-button type="success" style="margin-left: 15px;" :icon="Search">搜索</el-button>
                <el-button type="warning" :icon="Refresh">重置</el-button>
            </el-header>
            <el-main style="padding: 0;height: calc(100vh - 132px);">
                <el-container class="center">
                    <el-header style="height: 40px;">
                        <el-row>
                            <el-col :span="12">
                                <el-button type="primary" :icon="Plus" @click="handleAdd">添加</el-button>
                                <el-button type="success" :icon="Edit" :disabled="disabled">编辑</el-button>
                                <el-button type="danger" :icon="Delete" :disabled="disabled">删除</el-button></el-col>
                            <el-col :span="12" style="display: flex;justify-content: flex-end;">
                                <el-button @click="changeList">
                                    <el-icon>
                                        <View v-show="!isList" />
                                        <Hide v-show="isList" />
                                    </el-icon>
                                </el-button>
                            </el-col>
                        </el-row>
                    </el-header>
                    <el-main style="margin-top: 0;padding-top:5px ;padding-bottom: 0;">
                        <div class="to-cards" v-show="!isList">
                            <el-card class="card" v-for="(item, index) in outData" :key="index">
                                <el-image :url="item.img"></el-image>
                                <span>{{ item.name }}</span>
                            </el-card>
                        </div>
                        <div class="to-list" v-show="isList">
                            <el-table :data="outData" table-layout="fixed" stripe style="width: 100%;"
                                :fixed-header="true" height="100%" @row-click="handleView"
                                :header-cell-style="{ 'background-color': 'aliceblue', 'color': 'black' }">
                                <el-table-column prop="id" sortable label="昆虫编号" />
                                <el-table-column prop="name" label="昆虫名字" />
                                <el-table-column align="center" fixed="right" label="操作" width="200">
                                    <template #default="scope">
                                        <el-button type="primary" size="small" @click="handleEdit(scope.row, $event)">
                                            编辑
                                        </el-button>
                                        <el-button type="danger" size="small" @click="handleDelete(scope.row, $event)">
                                            删除
                                        </el-button>
                                    </template>
                                </el-table-column>
                            </el-table>
                        </div>
                        <el-row style="margin-top: 10px;">
                            <el-col :span="12">
                                <span style="font-size: 12px;font-family: '宋体';letter-spacing: 2px;">
                                    当前从第{{ currentPage * 8 + 1 }}显示到{{ currentPage * 8 + outData.length }}条数据，总共有{{
                                        data.length }}条数据,每页最多显示8条数据
                                </span>
                            </el-col>
                            <el-col :span="12" style="display: flex;justify-content: flex-end;">
                                <el-pagination size="small" background layout="prev, pager, next" :total="data.length"
                                    class="mt-4" :page-size="8" @current-change="handlePageChange" />
                            </el-col>
                        </el-row>
                    </el-main>
                </el-container>
            </el-main>
        </el-container>
    </div>
</template>

<style scoped>
.header {
    display: flex;
    align-items: center;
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

    .to-cards {
        display: flex;
        flex-wrap: wrap;
        width: 100%;
        height: 87%;
        background-color: rgb(245, 235, 223);
        padding: 0;

        .card {
            width: calc(25% - 12px);
            margin: 5px;
            max-height: calc(50% - 12px);
        }
    }

    .to-list {
        height: 87%;

    }

}
</style>
