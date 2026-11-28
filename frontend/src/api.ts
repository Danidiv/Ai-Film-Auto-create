import axios from "axios";
export const api=axios.create({baseURL:"/api/v1",timeout:20000});
export type Project={id:string;name:string;description:string|null;visual_style:string;target_duration:number;status:string;created_at:string};
export async function getProjects(){return (await api.get<Project[]>("/projects")).data;}
export async function createProject(input:{name:string;visual_style:string;target_duration:number}){return (await api.post<Project>("/projects",input)).data;}
