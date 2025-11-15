export const transformOrgData = (data) => {
  if (!data) return null;
  
  const orgData = data.data || data;
  
  // 只轉換必要的字段，並保留 type
  return {
    id: orgData.id,
    name: orgData.name_cn,
    title: `${orgData.org_code} - ${orgData.leader}`,
    type: orgData.type,  // 保留 type 屬性
    // 添加更多有用的信息到 tooltip 或節點顯示
    info: {
      leader: orgData.leader,
      deputy: orgData.deputy,
      region: orgData.region,
      area: orgData.area
    },
    children: Array.isArray(orgData.children) 
      ? orgData.children.map(child => transformOrgData(child))
      : undefined
  };
}; 