import  getJson  from './client';

console.log('typeof getJson in kpi.js =', typeof getJson);
// 30분 버킷 최근 5개
export const fetchKpiBars = async () => {
  console.log('typeof getJson in kpi.js =', typeof getJson);
  return getJson('/api/kpi/bars');
};