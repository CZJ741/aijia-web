// 年收入统一展示：接口返回万元数值，展示为 "12万" / "12.5万"
export const formatIncome = (value) => {
  if (value === null || value === undefined || value === '') return ''
  const num = Number(value)
  if (Number.isNaN(num)) return ''
  return `${Number(num.toFixed(1))}万`
}
