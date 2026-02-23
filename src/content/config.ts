import { defineCollection, z } from 'astro:content';

// 博客文章集合
const blogCollection = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    pubDate: z.date(),
    updatedDate: z.date().optional(),
    heroImage: z.string().optional(),
    series: z.string().optional(),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

// 项目集合
const projectsCollection = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    status: z.enum(['已上线', '开发中', '省一等奖', '国赛备赛', '比赛中', '架构完成', '已发布', '实验项目']),
    statusColor: z.enum(['success', 'warning', 'info', 'default']).default('default'),
    tags: z.array(z.string()).default([]),
    highlights: z.array(z.string()).default([]),
    heroImage: z.string().optional(),
    demo: z.string().optional(),
    github: z.string().optional(),
    techStack: z.array(z.object({
      category: z.string(),
      techs: z.array(z.string())
    })).optional(),
    startDate: z.string().optional(),
    endDate: z.string().optional(),
  }),
});

export const collections = {
  'blog': blogCollection,
  'projects': projectsCollection,
};
