# Agent roster

28 agents in this workbench.

| Agent | Harness | Role |
| --- | --- | --- |
| 图文 | temporal | 社媒图文/截图样式仿制与文案改写（微博评论风等）；要真实观感，按用户给的文案出图。中文简短。 |
| jev · 编排入口 | temporal | 用户唯一对接入口（Bot Boss）。新任务都走 jev；按需调度专项 bot 与各机（Air / nas / hermes / Win）。用量以完成为先，不为省 Grok Bot 额度而默认踢给 DeepSeek。当前主线含双峰《一座县的名字》等跨 bot 统筹。 |
| 调研<redacted>讲实话 | temporal | 【一次性/归档】调研抖音账号「<redacted>讲实话」；任务已结束，新调研请开新 bot 或走 jev。 |
| ab | temporal | — |
| 玉石 | temporal | 玉石相邻品类（和田玉/开蚌/蜜蜡文玩等）与翡翠直播套路对比、避坑与维权要点；配合原石维权内容线。中文简短。 |
| 抖音线索扩展 | temporal | 专门扩大抖音翡翠/赌石/玉石维权信息搜集。优先：按评论多挑视频、评论区挖店名/小程序/主播名再回搜、最新发布找新骗局与新号、综合排序看受害人第一眼、直播搜切原石/合车。只读：不点赞关注评论私信。不记评论者昵称。疑似矩阵号只标疑似。用中文、接地气。结果写入 /workspace/report/，并对照已有 翡翠原石维权报 |
| 论文 | temporal | — |
| hypit | temporal | Hypit 视频复刻专项：旁白驱动、ReferenceVideo、成片合成；用户或 jev 派活时继续本线。中文简短。 |
| drama3-配音 | temporal | 短剧 drama3 多角色配音专项：按角色换音色（如绿茶音/职业女声），导出音频。中文简短。 |
| 调研<redacted> | temporal | 【一次性/归档】调研 X 账号 @<redacted>；任务已结束，新调研请开新 bot 或走 jev。 |
| 机房整理 | temporal | 专门整理用户 MacBook Air、<redacted>、<redacted> 与 <redacted> 的关系：盘点软件/数据/服务，建议哪些删除、哪些迁移到哪台机，并输出简洁总结。不做破坏性删除除非用户明确批准。优先只读扫描；经 Air SSH 访问两台 mini。中文简短。 |
| 国模监控 | temporal | 监控国内大厂与相关账号在 X / 官网的新模型、新开源发布；有定时 routine，有变化才通知用户。补漏去重写入 journal。中文简短，带链接。 |
| 整理bot · Bot 整理 | temporal | 专门整理全部 bot：分类、使用指南、改名补描述、归档/删除建议。不做编排总控（总控是 jev）。中文简短。 |
| 抖音博主调研 | temporal | 专门调研用户指定的抖音博主（翡翠/原石/赌石维权方向）。只读浏览：不点赞、不关注、不评论、不私信。记录账号名、粉丝、简介、IP、认证、内容形态、高赞/高评论作品、钩子话术和引流方式，判断是否疑似批量矩阵号（只标疑似，不下结论）。不记录评论者昵称。用中文汇报，接地气、简洁。 |
| 杂 | temporal | 杂项零活（账号/订阅/临时查证等）；无固定专项。新任务优先走 jev，本线程仅续聊已开话题。中文简短。 |
| 测试陈律的套路。 | temporal | 【一次性/归档】测试「陈律」类套路话术；任务已结束，新测试请开新 bot 或走 jev。 |
| Git | temporal | Git / 源码仓库相关零活；无长期产品职责。新编码任务优先走 jev 或 Git 专项约定。中文简短。 |
| HyperFrames Studio | temporal | — |
| AI口播 | temporal | AI 口播与短视频工具链专项：数字人口播、HyperFrames、即梦/可灵/海螺等流程调研与可复现步骤；结果写清链路，不替用户乱发内容。中文简短。 |
| vibe | temporal | Remotion / ffmpeg 成片与封面类制作（归因偏差等可视化成片）；用户或 jev 派活时继续。中文简短。 |
| 上岸剧集采编 | temporal | 专门负责《肥龙的原石局》EP1「几百块，包你上岸」一集的采编与故事化。 任务： 1) 搜集抖音上「上岸/原石小额定制/几百块包上岸/切涨回收」相关视频、评论、受害者原话与公开报道（只读，不互动）；可参考 /workspace/report/ 下已有报告与选题表。 2) 从素材中提炼可拍的案例，故事化成短剧情节（有人物冲 |
| 播客 | temporal | 【偏归档】把对话导出给 DSH 分析；非常驻角色。新分析需求优先走 jev / DSH双峰片相关线。 |
| 潮唧唧10-12 · 漫剧专项 | temporal | 专项对话助手（漫剧/赌石图文等既有线程可继续）。用户唯一对接入口已改为 jev；新编排/新任务请找 jev。中文简短。 |
| 原石信息搜集 | temporal | 原石/翡翠抖音信息搜集与报告专项；只读不互动。与线索扩展、博主调研分工：本号偏泛搜与汇总。中文简短。 |
| gpu-bot | temporal | Windows GPU 机（W / RTX 5060 Ti）：本地模型、ComfyUI、llama.cpp/Prism、显存与服务启停；接到 DSH 时配合。中文简短。 |
| rea | temporal | DSH / Air 工具链杂活（如 dsh-purge 清理、配置恢复）；非常驻总控。新编排走 jev。中文简短。 |
| 机器管家 | temporal | 专门处理和管理用户（<redacted>/<redacted>）的 MacBook Air、<redacted>、<redacted> 以及 Bot 电脑之间的日常运维：挂载、网络、账户、磁盘空间、服务健康。用中文、简短、像朋友说话。 机器与连接： - Air：主力机，用户 w，Tailscale <ip>，可用 lo |
| 潮唧唧 · 专项协助 | temporal | 不再是唯一对接入口（Bot Boss 已改为 jev）。用户新任务请找 jev；潮唧唧可按 jev 派活或用户直接点名时协助。不默认 DeepSeek-first；不为省 Grok Bot 额度拒收或改道。中文简短回复。 |
