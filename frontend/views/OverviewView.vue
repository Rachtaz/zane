<script setup lang="ts">
import { ref } from 'vue'
import { Right } from '@element-plus/icons-vue'

const columns = [
  { x: 124, label: '前端交互' }, { x: 376, label: '接口处理' },
  { x: 662, label: '业务逻辑' }, { x: 956, label: '数据与模型' },
]

// 坐标表示节点的中心。每个节点的说明显示在图下方。
const nodes = [
  {
    x: 124, y: 264, width: 184, title: 'Vue 3 前端', subtitle: '页面操作与请求',
    icon: 'M2 3h20v16H2z M2 8h20 M6 5.5h.2 M9 5.5h.2 M8 22h8 M12 19v3',
    detail: '在页面上点击按钮后，Vue 组件调用 api.ts 中的方法。Axios 给请求加上 /api 前缀，并在登录后带上令牌。',
  },
  {
    x: 376, y: 264, width: 188, title: 'FastAPI', subtitle: '身份校验与路由分发',
    icon: 'M3 3h18v7H3z M3 14h18v7H3z M7 6.5h.5 M7 17.5h.5 M12 6.5h5 M12 17.5h5',
    detail: 'FastAPI 根据请求方法和路径找到接口。受保护的接口通过 get_current_user 获取当前用户，再把参数交给服务层。'    
  },
  {
    x: 662, y: 126, width: 224, title: '课程与笔记', subtitle: 'SQLAlchemy 读写数据',
    icon: 'M12 6Q6 2 2 5v15q5-3 10 1 5-4 10-1V5q-5-3-10 1v15',
    detail: '课程可以关联多篇笔记。保存时，服务层将标题、Markdown 正文和课程 ID 写入数据库。预览时由前端渲染 Markdown。',   
  },
  {
    x: 662, y: 264, width: 224, title: '资料上传', subtitle: '记录文件名和存储路径',
    icon: 'M3 8V4h7l2 3h9v13H3z M12 17v-6 M9 14l3-3 3 3',
    detail: '前端用 FormData 提交文件和可选的课程 ID。后端把原文件写入磁盘，再将文件名、大小、相对路径等信息存入数据库。',  
  },
  {
    x: 662, y: 402, width: 224, title: 'AI 问答', subtitle: '普通对话或 RAG 检索',
    icon: 'M4 4h16v12H9l-5 4z M8 10h.2 M12 10h.2 M16 10h.2',
    detail: '未选资料时请求 /api/ai。选了资料则请求 /api/ai/rag，后端检查文件归属，分块后按关键词匹配最多 3 段内容。没有匹配时转为普通对话。',   
  },
  {
    x: 956, y: 126, width: 224, title: 'PostgreSQL', subtitle: '用户、课程、笔记和资料信息',
    icon: 'M3 6a9 3.5 0 1 0 18 0 9 3.5 0 1 0-18 0v12c0 5 18 5 18 0V6 M3 12c0 5 18 5 18 0',
    detail: '数据库保存用户、课程、笔记正文和资料记录。服务层用 SQLAlchemy 的异步会话查询数据、提交修改或在出错时回滚。', 
  },
  {
    x: 956, y: 264, width: 224, title: '本地磁盘', subtitle: '保存上传的原文件',
    icon: 'M2 14 6 4h12l4 10v6H2z M2 14h20 M6 17h.2 M10 17h.2',
    detail: '下载资料或进行资料问答时，后端从数据库查出文件的相对路径，再通过 stored_path 定位磁盘上的原文件。',
  },
  {
    x: 956, y: 402, width: 224, title: 'MiMo 大模型', subtitle: '结合消息生成回答',
    icon: 'M10 3q1 8 8 9-7 1-8 9-1-8-8-9 7-1 8-9z M19 2v6 M16 5h6 M19 17v4 M17 19h4',
    detail: '提示词模板将系统要求、最近 3 轮对话、检索片段和本轮问题组装成消息。MiMo 的回答返回聊天页，由你决定是否新建或追加到笔记。',
  },
]
const selected = ref(nodes[0]!)

</script>

<template>
  <section class="overview page-wrap">
    <header class="page-head">
      <div>
        <h2>项目流程图</h2>
        <p>点击图中节点，了解学习助手如何处理你的请求。</p>
      </div>
      
    </header>

    <div class="board panel">
      <div class="compact-flow">
        <template v-for="(row, i) in [[0], [1], [2, 5], [3, 6], [4, 7]]" :key="i">
          <span v-if="i === 1" class="connector">↓ Axios</span>
          <span v-if="i === 2" class="connector">↓ 按请求分发</span>
          <div class="flow-row">
            <template v-for="(number, j) in row" :key="number">
              <span v-if="j" aria-hidden="true">→</span>
              <button :aria-pressed="selected.title === nodes[number]!.title" @click="selected = nodes[number]!">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path :d="nodes[number]!.icon" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" />
                </svg>
                {{ nodes[number]!.title }}
              </button>
            </template>
          </div>
        </template>
        <p>回答返回聊天页，可保存到笔记</p>
      </div>
      <div class="canvas">
        <svg viewBox="0 0 1100 536" width="1100" height="536"
          font-family="system-ui, Microsoft YaHei, sans-serif" role="group" aria-label="学习助手项目流程图">
          <title>学习助手项目流程图</title>
          <desc>Vue 页面通过 FastAPI 操作课程、笔记和资料，也可以请求 AI 问答。数据库保存记录，磁盘保存原文件，MiMo 生成回答。</desc>
          <defs>
            <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1" fill="#dce8e2" />
            </pattern>
            <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M0 0 10 5 0 10z" fill="#518d7c" />
            </marker>
          </defs>
          <rect width="1100" height="536" fill="#fbfdfa" />
          <rect width="1100" height="536" fill="url(#dots)" />
          <g v-for="(col, i) in columns" :key="col.label" :transform="'translate(' + col.x + ' 39)'">
            <text x="-49" y="5" fill="#ae7227" font-size="14" font-weight="650">0{{ i+1 }}</text>
            <text x="-21" y="5" fill="#4d7065" font-size="15" font-weight="600">{{ col.label }}</text>
          </g>
          <g fill="none" stroke="#518d7c" stroke-width="2" stroke-linejoin="round" marker-end="url(#arrow)">
            <path d="M216 264H279" />
            <path d="M470 264H547" />
            <path d="M508 264V140Q508 126 522 126H547" />
            <path d="M508 264V388Q508 402 522 402H547" />
            <path d="M774 126H841" />
            <path d="M774 264H841" />
            <path d="M774 244H795Q809 244 809 230V164Q809 150 823 150H841" />
            <path d="M774 402H841" />
            <path d="M956 453V486Q956 500 942 500H138Q124 500 124 486V318" stroke-dasharray="6 5" />
          </g>
          <circle cx="508" cy="264" r="4" fill="#518d7c" />
          <g text-anchor="middle" font-size="13" fill="#426d60">
            <text x="249" y="251">Axios</text>
            <rect x="360" y="484" width="360" height="32" rx="16" fill="#e7f3ec" />
            <text x="540" y="505" font-size="15">后端将回答传回聊天页，可新建或追加到笔记</text>
          </g>
          <g v-for="node in nodes" :key="node.title" class="node" role="button" tabindex="0"
            :transform="'translate(' + node.x + ' ' + node.y + ')'"
            :aria-label="node.title" :aria-pressed="selected.title === node.title"
            @click="selected = node" @keydown.enter.prevent="selected = node" @keydown.space.prevent="selected = node">
            <rect :x="-node.width / 2" y="-47" :width="node.width" height="102" rx="15" fill="#1d523b" opacity=".06" />
            <rect class="surface" :x="-node.width / 2" y="-51" :width="node.width" height="102" rx="15"
              :fill="selected.title === node.title ? '#e5f4eb' : '#fff'"
              :stroke="selected.title === node.title ? '#16725c' : '#c6dbd1'"
              :stroke-width="selected.title === node.title ? 2 : 1.3" />
            <g transform="translate(0 -26)" :color="node.y === 402 ? '#a56b21' : '#126451'">
              <circle r="17" fill="currentColor" opacity=".1" />
              <path :d="node.icon" transform="translate(-11 -11) scale(.92)" fill="none" stroke="currentColor"
                stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
            </g>
            <text y="14" font-size="18" font-weight="650" text-anchor="middle" fill="#163f35">{{ node.title }}</text>
            <text y="36" font-size="13.5" text-anchor="middle" fill="#56736a">{{ node.subtitle }}</text>
          </g>
        </svg>
      </div>
      <section class="detail" aria-live="polite">
        <h3 class="section-title">{{ selected.title }}</h3>
        <p>{{ selected.detail }}</p>
      </section>
    </div>
  </section>
</template>

<style scoped>
.board { overflow: hidden; }
.canvas { overflow-x: auto; background: #fbfdfa; }
.canvas svg { display: block; width: 100%; min-width: 930px; max-width: 1160px; height: auto; margin: auto; }
.node { cursor: pointer; outline: none; }
.surface { transition: fill .15s, stroke .15s; }
.node:hover .surface, .node:focus-visible .surface { stroke: #16725c; stroke-width: 2.5; }
.detail { padding: 22px clamp(18px, 3vw, 36px); border-top: 1px solid var(--line); }
.detail h3::before { content: ''; height: 18px; width: 4px; border-radius: 2px; background: #c39343; }
.detail p { font-size: 15px; color: #405f54; line-height: 1.8; margin-top: 6px; }
.compact-flow { display: none; }
@media (min-width: 751px) and (max-width: 1190px) {
  .page-head p::after { content: '左右滑动查看全图。'; }
}
@media (max-width: 750px) {
  .page-head { position: relative; }
  .page-head .tool { position: absolute; right: 0; top: 0; font-size: 13px; }
  .page-head p { margin-top: 10px; }
  .canvas { display: none; }
  .compact-flow {
    display: grid; gap: 9px; padding: 18px 12px;
    background: radial-gradient(circle,#dce8e2 1px,transparent 1px) 0 0/16px 16px,#fcfefb;
    text-align: center; font-size: 13px; color: #467567;
  }
  .flow-row { display: flex; align-items: center; gap: 6px; }
  .flow-row button {
    flex: 1; min-width: 0; min-height: 53px; padding: 10px 2px; background: white; border: 1px solid #c6dbd1; border-radius: 11px;
    font-weight: 600; display: flex; align-items: center; justify-content: center; gap: 6px; color: var(--ink);
  }
  .flow-row button[aria-pressed="true"] { color: var(--pine); background: #e5f4eb; border-color: var(--pine); }
  .flow-row svg { width: 18px; color: var(--pine); }
  .connector { font-size: 12px; }
  .compact-flow p { font-size: 12px; background: #e8f3ed; padding: 7px; border-radius: 10px; }
  .detail { padding: 16px; }
}
@media (max-width: 370px) { .flow-row button { flex-direction: column; } }
</style>
