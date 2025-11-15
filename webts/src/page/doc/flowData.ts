export interface FlowStep {
    id: string
    title: string
    summary: string
    steps: string[]
  }
  
  export const flowData: FlowStep[] = [
    {
      id: "ctx",
      title: "上下文處理流程",
      summary: "組裝 prompt 與對話歷史，選擇性加入摘要記憶。",
      steps: [
        "抓取最近 3~5 筆對話",
        "插入 System Prompt",
        "選擇性加入摘要記憶"
      ]
    },
    {
      id: "stream",
      title: "流式回應流程",
      summary: "LLM 回應採用 stream 模式即時顯示。",
      steps: [
        "呼叫 OpenAI API（stream: true）",
        "前端逐字回傳顯示",
        "允許使用者中斷回應"
      ]
    },
    {
      id: "log",
      title: "對話儲存流程",
      summary: "將對話內容與 metadata 儲存至 DB。",
      steps: [
        "寫入問答紀錄與使用者 ID",
        "加入時間、session、標籤資訊"
      ]
    },
    {
      id: "vector",
      title: "語義向量化流程",
      summary: "異步向量化並儲存至個人化向量庫。",
      steps: [
        "語義摘要與分類",
        "產生 embedding 向量",
        "儲存至 Qdrant/Chroma"
      ]
    }
  ]
  