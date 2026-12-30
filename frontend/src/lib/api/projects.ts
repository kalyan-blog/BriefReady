import { api } from './client';
import type { Project, Summary, Approval, Content, Requirement, Run } from '#lib/types/index.ts';
const path = (id: string) => '/projects/' + id;
export const projects = () => api<Summary[]>('/projects');
export const save = (data: Approval, title: string) =>
  api<Project>('/projects', 'POST', { ...data, title });
export const project = (id: string) => api<Project>(path(id));
export const remove = (id: string) => api<void>(path(id), 'DELETE');
export const rename = (p: Project, title: string) =>
  api<Project>(path(p.id), 'PUT', { revision: p.revision, title });
export const reanalyze = (p: Project) =>
  api<Project>(path(p.id) + '/reanalyze', 'POST', { revision: p.revision });
export const update = (p: Project, r: Requirement) =>
  api<Project>('/requirements/' + r.id, 'PUT', {
    revision: p.revision,
    requirement_text: r.requirement_text,
    user_status_override: r.user_status_override,
    checked: r.checked
  });
export const discard = (p: Project, r: Requirement) =>
  api<Project>('/requirements/' + r.id + '?revision=' + p.revision, 'DELETE');
export const answer = (p: Project, id: string, is_answered: boolean) =>
  api<Project>(path(p.id) + '/questions/' + id, 'PUT', { revision: p.revision, is_answered });
export const saveBrief = (p: Project, brief_content: Content) =>
  api<Project>(path(p.id) + '/brief', 'PUT', { revision: p.revision, brief_content });
export const run = (id: string, n: number) => api<Run>(path(id) + '/runs/' + n);
