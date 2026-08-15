# the-Directed-Energy-Counter-UAV-Simulatorthe-Directed-Energy-Counter-UAV-Simulator
五角大楼一位高级技术官员呼吁军工业界协助军方开发“更轻便、更高效”的定向能武器，以用于机载特种作战任务或拦截无人机。相比之下，美国空军近期在相关领域的研发工作显得较为沉寂。对于美军各军种而言，定向能系统（如高能激光器和高功率微波系统）是昂贵弹药的绝佳替代品。这类系统不仅“弹药”储备量大，且相比高爆武器，在人口稠密地区使用时所造成的附带损伤风险更低。负责关键技术的国防部助理部长多德（Dod）8月12日在社交媒体平台X上发文表示，这项前景广阔的技术正在“走出实验室，走向战场”，但他同时也强调仍有关键工作亟待完成。五角大楼需要工业界在缩小系统尺寸、降低重量及提升功率方面做出更多努力。多德写道：“尺寸、重量和功率决定了设备能否升空。我们希望将这些技术应用于飞机和高空平台，以执行反无人机、远征作战、特种作战任务以及干扰敌方指挥控制系统。”多德向业界传达的信息十分明确：“拿出你们最好的产品来。不要提供那种实验室演示品，我们需要的是能放在靶场上进行压力测试的实战硬件。”美国空军对定向能武器表现出浓厚兴趣，希望能以此防御针对空军基地的无人机袭击。空军部长特洛伊·E·梅因克曾在5月20日向国会作证时表示，空军“正着力发展从电子战到定向能再到动能武器的各种能力，旨在保护我们的空军人员和国民警卫队”。尽管美国空军研究实验室多年来一直致力于高功率微波技术的研发，但其战术高功率作战响应系统（THOR）最后一次公开测试是在2023年。当时，这套拖车大小的系统在演示中“极其有效地”瘫痪了一群无人机。空军研究实验室随后宣布正在研发THOR的后续系统——“Mjolnir”（取自北欧神话中雷神托尔的锤子），但此后未再公布新的测试计划。在空军2027财年预算申请中，有9180万美元用于定向能技术的研究、开发、测试和评估，但采购账户中并未提及该项技术。根据预算文件，空军预计在2028至2031财年期间，还将投入4.066亿美元用于该技术的进一步研究。据参与空军反无人机点防御工作的官员透露，空军有可能通过第401联合跨部门特遣部队（JIATF 401）获取包括定向能技术在内的商用能力。除打击敌方无人机外，空军另一项主要的定向能武器计划是机载高能激光器（AHEL）。该计划原定装备于特种作战AC-130J炮艇机，但据Military.com报道，由于错过了“可用的集成和飞行测试窗口期”，该项目已于2024年被取消。除了关注尺寸和威力，多德还批评了关键技术的实弹测试数量不足。“我们需要进行更多、更及时的实弹射击，”多德写道，“要在实地进行实弹射击，并让真正使用这些系统的部队——空军、陆军、海军、太空部队——参与其中。测试不能仅限于每年在靶场进行一次，必须使其成为例行程序。”第401联合跨部门特遣部队执行主任大卫·巴尼亚蒂表示，随着美国空域对定向能武器试验限制的放宽，这一目标有望实现。“我们现在已获准在国家空域使用高能激光，”巴尼亚蒂8月12日在阿拉巴马州亨茨维尔举行的太空与导弹防御研讨会上说道。他补充道，特遣部队目前正在边境进行“作战评估”，该地区已成为新的作战试验场，并作为将新能力引入国家空域的跳板。今年4月，五角大楼和联邦航空管理局（FAA）“完成了对高能激光反无人机系统的彻底安全评估”，此后美国对定向能技术的测试限制有所放松。此前，FAA曾在2月份暂时关闭了埃尔帕索上空的所有飞行交通，原因即是美军向美墨边境上空发射了一枚用于反无人机行动的激光武器。多德在帖文中还强调了系统集成的重要性，指出五角大楼需要将“所有传感器融合在一起，形成一幅图像”。他写道：“必须能同时追踪并击败多种威胁。定向能武器必须与动能和非动能手段协同运作，以便操作人员在几秒钟内选择正确的打击效果。”

RUN:
pip install matplotlib
python dew_simulation_map_en.py

Feature,Description
Setup GUI,"Mode, systems, waves, UAV count — click Start simulation"
Multi-wave,Successive UAV raids against one DEW
Side-by-side,"Two systems, same raid seed"
Probability,Cooldown between shots; misses and leakers possible
Keys,Space pause · ↑/↓ speed · S save PNG · Q quit

A senior Pentagon technology official has called on the defense industry to help the U.S. military develop “lighter, more efficient” directed-energy weapons for airborne special operations missions and drone interception. By comparison, the U.S. Air Force’s recent development efforts in this area appear to have been relatively subdued.

For all branches of the U.S. military, directed-energy systems, such as high-energy lasers and high-power microwave systems, offer an attractive alternative to expensive conventional munitions. Such systems not only provide a virtually inexhaustible “ammunition” supply, but also pose a lower risk of collateral damage than high-explosive weapons when used in densely populated areas.

Doug Beck, the Pentagon’s Assistant Secretary of Defense for Critical Technologies, wrote on the social media platform X on August 12 that this promising technology is “moving out of the laboratory and onto the battlefield,” while emphasizing that significant work remains to be done.

The Pentagon needs the defense industry to make greater progress in reducing system size and weight while increasing power output. Beck wrote: “Size, weight and power determine whether these systems can get airborne. We want to put these technologies on aircraft and high-altitude platforms for counter-drone missions, expeditionary operations, special operations, and disrupting adversary command-and-control systems.”

Beck’s message to industry was unequivocal: “Bring your best products. Don’t bring us a laboratory demonstration; we need operational hardware that can be put on a range and stress-tested.”

The U.S. Air Force has shown strong interest in directed-energy weapons, hoping to use them to defend air bases against drone attacks. Air Force Secretary Troy E. Meink told Congress on May 20 that the service was “focused on developing capabilities ranging from electronic warfare to directed energy to kinetic weapons” to protect Air Force personnel and National Guard forces.

Although the Air Force Research Laboratory (AFRL) has worked for years on high-power microwave technology, its Tactical High-Power Operational Responder, or THOR, was last publicly tested in 2023. At the time, the trailer-sized system was described as being “extremely effective” at disabling a swarm of drones during a demonstration. AFRL subsequently announced that it was developing a successor to THOR called “Mjolnir,” named after the hammer of Thor in Norse mythology, but it has not released any further testing plans since then.

The Air Force’s fiscal year 2027 budget request includes $91.8 million for research, development, testing and evaluation of directed-energy technologies, but the technology does not appear in the procurement accounts. According to budget documents, the Air Force expects to spend an additional $406.6 million on further research into the technology between fiscal years 2028 and 2031.

Officials involved in the Air Force’s counter-drone point-defense efforts said the service could potentially obtain commercially available capabilities, including directed-energy technologies, through Joint Interagency Task Force 401 (JIATF 401).

In addition to countering enemy drones, another major Air Force directed-energy weapons program is the Airborne High Energy Laser (AHEL). The system was originally intended to be installed on the Air Force Special Operations Command’s AC-130J gunship. However, according to Military.com, the program was canceled in 2024 after it missed an “available integration and flight-test window.”

Beyond focusing on size and power, Beck also criticized the insufficient number of live-fire tests for these critical technologies.

“We need more live fires, and we need them sooner,” Beck wrote. “We need to conduct live fires in the field and involve the forces that will actually use these systems—the Air Force, Army, Navy and Space Force. Testing cannot be limited to one range event per year; it has to become routine.”

David Bagnati, executive director of JIATF 401, said this goal could become achievable as restrictions on testing directed-energy weapons in U.S. airspace are eased.

“We are now authorized to use high-energy lasers in the National Airspace System,” Bagnati said on August 12 at the Space and Missile Defense Symposium in Huntsville, Alabama.

He added that the task force is currently conducting “operational assessments” along the border, which has become a new proving ground and a stepping stone for introducing new capabilities into the National Airspace System.

In April, the Pentagon and the Federal Aviation Administration (FAA) “completed a thorough safety assessment of high-energy laser counter-drone systems,” after which restrictions on testing directed-energy technologies in the United States were eased. Previously, in February, the FAA temporarily shut down all air traffic over El Paso after the U.S. military fired a laser weapon over the U.S.-Mexico border as part of a counter-drone operation.

In his post, Beck also emphasized the importance of system integration, noting that the Pentagon needs to “fuse all the sensors together into a single picture.”

He wrote: “We must be able to track and defeat multiple threats simultaneously. Directed-energy weapons must operate in concert with kinetic and non-kinetic capabilities so that operators can select the right effect against the right target within seconds.”
