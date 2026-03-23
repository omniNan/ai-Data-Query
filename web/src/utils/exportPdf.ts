import jsPDF from 'jspdf'
import html2canvas from 'html2canvas'

/**
 * 导出HTML元素为PDF
 * @param element 要导出的DOM元素
 * @param filename 文件名（不含扩展名）
 */
export async function exportToPdf(element: HTMLElement, filename: string): Promise<void> {
  try {
    // 使用html2canvas将DOM转为canvas
    const canvas = await html2canvas(element, {
      scale: 2,
      useCORS: true,
      logging: false,
      backgroundColor: '#ffffff'
    })

    const imgData = canvas.toDataURL('image/png')
    const imgWidth = 190 // A4宽度（mm）- 左右边距
    const pageHeight = 277 // A4高度（mm）
    const imgHeight = (canvas.height * imgWidth) / canvas.width
    let heightLeft = imgHeight

    const pdf = new jsPDF('p', 'mm', 'a4')
    let position = 10

    // 添加第一页
    pdf.addImage(imgData, 'PNG', 10, position, imgWidth, imgHeight)
    heightLeft -= pageHeight

    // 如果内容超过一页，添加更多页
    while (heightLeft > 0) {
      position = heightLeft - imgHeight + 10
      pdf.addPage()
      pdf.addImage(imgData, 'PNG', 10, position, imgWidth, imgHeight)
      heightLeft -= pageHeight
    }

    // 下载PDF
    pdf.save(`${filename}.pdf`)
  } catch (error) {
    console.error('PDF导出失败:', error)
    throw error
  }
}
