# Local original page extracts

## G-07 Liu 2026 design, attachment PMBMWG2M

### PDF physical page 7
L. Liu et al.
Fig. 2. Research hypothesis model framework.
PKULaw (https://www.pkulaw.com/), one of the most professional
and comprehensive legal databases in China, and were further supple-
mented by secondary data collected from official government websites.
A Python-based automated web crawler was employed to collect energy
policies enacted by Chinese governments spanning from 1980 to 2023,
with the search strategy detailed in Appendix Table A1. The extensive
dataset includes a total of 16,725 energy policies. Concurrently, we also
gathered metadata for each policy, which includes crucial information
such as (1) number, (2) title, (3) textual content, (4) issuing and
executing date, (5) issuing authority, (6) effective status, (7) policy
category (area of law), and (8) validity level.
Before evaluating the policy mix, it is essential to first dismantle
its constituent parts. This entails pinpointing the elements within each
policy, including its objectives, instruments, and intensity attributes.
Intensity represents the degree to which elements occupy awareness
and agenda in the policy, aiding in the assessment of resources and
efforts invested in relevant elements (Schmidt and Sewerin, 2019). In
existing research, terms such as stringency and intensity are frequently
used interchangeably to characterize the extent and breadth of policy
intervention, but they generally apply to a restricted array of policy
tools (Knill et al., 2012; Schmidt and Sewerin, 2019). In this paper,
we adopt the concept of attention within the realm of public policy
to gauge intensity (Jones et al., 2009). As a critical resource, attention
exerts a profound influence on government resource distribution, policy
agendas, and outcomes. The amount of text dedicated to a particular
policy element within a policy document serves as an indicator of the
government’s degree of attention towards that element (Sun et al.,
2025; Yuan et al., 2025). The topic word-based automated indexing
method has been widely applied in policy text analysis and the mea-
surement of governmental attention (Howoldt, 2024; Liu et al., 2023;
Sun et al., 2025; Yuan et al., 2025; Zhang et al., 2022; Zhang and Qin,
2018). Its core mechanism relies on a bag-of-words model constructed
from a document-term matrix and operates through a domain-specific
dictionary for element identification. Topic words encapsulate potential
patterns in the description of relevant elements, highlighting areas
of attention focus, and have previously been employed in discerning
policy tools and other elements (Howoldt, 2024; Zhang et al., 2022).
Building on this foundation, the present study adapts and extends the
method to the context of energy policy by developing a specialized
dictionary system tailored to energy policy analysis. This framework
provides a technical basis for the quantitative identification and com-
parative assessment of policy mixes. The categorization of each policy
element and its associated topic words was derived from existing liter-
ature (Kong et al., 2020; Liao, 2016; Ortiz and Leal, 2020; Zhang 

### PDF physical page 8
L. Liu et al.
𝑃𝐼𝑁𝑇 =
𝑁
∑𝑁
1 𝐸𝑖
(2)
Given the finite number of element units that can be integrated
with policy element i, the quantity of policies containing element i
exhibits a linear growth trend with each policy release, ultimately
leading to a cumulative path dependence. To mitigate this challenge,
an average-based adjustment approach utilizing Eq. (3) is employed
to modulate interdependencies. Here, k represents the policies issued
by city c prior to the release of policy P, while 𝑁𝑝𝑡 denotes the tally
of preceding policies. Consequently, the policy mix novelty of city c
in year t is determined as the inverse of the mean value of all policy
interdependencies within that year, as shown in Eq. (4).
𝑃𝑀𝐼𝑁𝑇 =
𝑃𝐼𝑁𝑇
∑𝑁𝑝𝑡
𝑘=1
𝑃𝐼𝑁𝑇 𝑘∕𝑁𝑝𝑡
(3)
𝑁𝑜𝑣𝑒𝑙𝑡𝑦𝑡
𝑐 = (
𝑁𝑡
∑
𝑚=1
𝑃𝑀𝐼𝑁𝑇 ∕𝑁𝑡)−1
(4)
3.2.2. Measurement of policy mix complementary
Policy mix complementarity pertains to the degree of complemen-
tarity or divergence exhibited by the policy instruments employed in
two distinct policies in pursuit of identical objectives. This concept
encapsulates the dual dimensions of divergence and synergy. Larsson
and Finkelstein (1999) initially introduced the concept of technological
complementarity, defining it as the extent of disparity in problem-
solving approaches and technical knowledge within narrower technical
domains under the same broad domain. Technological complemen-
tarity, encompassing both synergy and difference, closely aligns with
the concept of policy mix complementarity. Drawing inspiration from
the measurement approach proposed by Makri et al. (2009) for tech-
nological complementarity, this article presents a methodology for
quantifying the complementarity of policy mixes. Specifically, the com-
plementarity between Policy A and Policy B can be calculated as
follows:
complementarity(𝐴 ← 𝐵) =
𝑛
∑
𝑡=1
(
𝑃𝐴𝑡
∑𝐴𝑖
𝑖=1
count(𝐴𝑖) + 𝑃𝐵𝑡
∑𝐵𝑖
𝑖=1
count(𝐵𝑖)
∑𝐴𝑖
𝑖=1
count(𝐴𝑖) +
∑𝐵𝑖
𝑖=1
count(𝐵𝑖)
(5)
−
∑𝑆
𝑖=1
(𝑃𝐴𝑡count(𝐴𝑖) + 𝑃𝐵𝑡count(𝐵𝑖))
∑𝐴𝑖
𝑖=1
count(𝐴𝑖) +
∑𝐵𝑖
𝑖=1
count(𝐵𝑖)
×
∑𝐴𝑖
𝑖=1
𝑃𝐴𝑡count(𝐴𝑖)
∑𝐴𝑖
𝑖=1
count(𝐴𝑖)
)
where n represents the number of common policy objectives included
in Policy A and Policy B, 𝑃𝐴𝑡 and 𝑃𝐵𝑡 denote the intensity ratio of
objective t in Policy A and B, expressed as the intensity of objective t
divided by the total intensity of all objectives. 𝐴𝑖 and 𝐵𝑖 refer to the
𝑖th policy instruments in Policy A and B, respectively. count(𝐴𝑖) and
count(𝐵𝑖) indicate the intensity of policy instrument or measure i in
Policy A and B, respectively. s denotes the number of shared policy
instruments between Policy A and B. The complementarity of each
policy enacted by city c is determined as the mean complementarity
of that policy with all preceding policies, illustrated by Eq. (6).
𝑃𝐶𝑂𝑀 = 𝐴𝑉 𝐺(𝑐𝑜𝑚𝑝𝑙𝑒𝑚𝑒𝑛𝑡𝑎𝑟𝑦(𝑃𝑖−1 ← 𝑃 )) (6)
𝐶𝑜𝑚𝑝𝑙𝑒𝑚𝑒𝑛𝑡𝑡
𝑐 =
𝑁𝑡
∑
𝑚=1
𝑃𝐶𝑂𝑀 𝑚∕𝑁𝑡 (7)
Here, 𝑃𝑖−1 represents the policies issued by city c prior to the issuance
of policy P. Furthermore, the policy mix complementarity of city c in
year t is disclosed through the average complementarity of all policies
issued during that period, as outlined in Eq. (7), where 𝑁𝑡 represents
the

## G-07 Hu 2023 design, attachment ZASSSG5M

### PDF physical page 1
Energy Economics 127 (2023) 107104
Available online 12 October 2023
0140-9883/© 2023 Elsevier B.V. All rights reserved.
Which combinations of renewable energy policies work better? Insights
from policy text synergies in China
Xing Hu a,b
, Shiwei Yu a,b,*
, Xu Fang a,b
, Marten Ovaere c,d
a
Center for Energy Environmental Management and Decision-making, China University of Geosciences, Wuhan 430074, China
b
School of Economics and Management, China University of Geosciences, Wuhan 430074, China
c
Department of Economics, Ghent University, Ghent 9000, Belgium
d
School of Environment, Yale University, United States of America
A R T I C L E I N F O
Keywords:
Renewable energy policy
Synergistic effectiveness
Policy text
Policy tool
A B S T R A C T
Policy synergy is crucial to achieving unified national strategies in the effective implementation of policy. This
study investigates the synergistic effectiveness of China's renewable energy (RE) policy tools by analyzing 7920
RE policy texts issued by provincial governments between 2005 and 2020. By proposing the “Policy Text
Quantification-Association Rule Mining-Synergy Effect Test” framework, we explore how the interaction be­
tween five policy tools affects Chinese provincial RE development. Results show that provincial policy texts
mainly use targets & planning and industrial development with lower stringency than the other three tools. More
importantly, targets & planning policies interact positively with operations management and industrial devel­
opment, as they help reduce the uncertainty during concrete implementation in achieving expected targets and
plans. On the other hand, industrial development and financial support policies could potentially repeat in­
centives on specific industries or enterprises, amplify unequal resource allocation and market distortion, failing
to generate synergy effects.
1. Introduction
The urgency to address climate change and environmental degra­
dation has spurred an international consensus on the pivotal role of
renewable energy (RE) in curbing emissions and transitioning towards
sustainable energy sources. As of 2022, 183 signatories to the Paris
Agreement have included RE components in their nationally determined
contributions, with 143 having set quantified targets (IRENA, 2022). As
a pioneer of RE development, China has been the country with the
fastest growth rate of RE installed capacity globally since 2010. In 2022,
the RE installed capacity and generation reached 1213 GW and 2700
TWh, respectively (NEA, 2023). However, in 2021, China's RE con­
sumption only accounted for 14.2% of primary energy consumption
(NEA, 2022), which is lower than 46.2% in Brazil, 40.3% in Denmark,
29.9% in Canada, and 19.5% in Germany (BP, 2022). There is still a
considerable gap between the share of RE consumption and China's
“dual carbon” goal, where RE accounts for 25% in 2030 and more than
80% in 2060. In addition, renewable power curtailment still exists due
to the incoordination between RE installed capacity, power trans­
mission, and consumption (Yu et al., 2022). Theref

## G-06 Edmondson 2019 framework, attachment SI6RV8G7

### PDF physical page 6
4.1.2. Interpretive effects
The policy mix also produces interpretive effects, providing in-
formation and changing patterns of cognition, understanding and
meaning (Pierson, 1993), thereby creating or changing visions and
expectations of actors (Jacobsson and Bergek, 2011; Smith and Raven,
2012). This is important in sustainability transitions as actors’ percep-
tions can influence investment decisions and innovative activities
(Hekkert et al., 2007; Jacobsson and Bergek, 2011), including: enga-
ging in green R&D (Hekkert et al., 2007), the formation of learning
networks (Mourik and Raven, 2006) and advocacy coalitions to lobby
for resources for more sustainable alternatives (Bergek et al., 2008).
If actors perceive apparent ‘failings’ in the design of either in-
dividual policy mix elements (strategies and instruments) or the mix as
a whole, it can influence stakeholders’ opinions of the capabilities of the
public sector actors charged with design and implementation of the
mix, and/or can be seen as indications of limited political will to
achieve policy objectives. For example, a policy strategy to promote
sustainable innovation may establish expectations about future re-
source effects beneficial to niche actors, as it provides guidance and a
mandate for the design of individual instruments, as well as the com-
position of the instrument mix. Yet, if actors perceive instruments as
providing insufficient resources to achieve policy objectives, this in-
consistency may negatively influence the cognitions of actors regarding
the strength of the political will behind the stated policy objectives
(Reichardt et al., 2016).
In such instances, policy makers may wish to appear to support an
area of development for political benefit (such as electoral payoffs),
while being reluctant to devote sufficient resources due to split in-
centives, close networks between incumbents and state actors or budget
constraints (Patashnik and Zelizer, 2009). Consequently, the credibility
of the policy mix, i.e. the extent to which it is considered believable and
reliable (Rogge and Reichardt, 2016), will influence the perceptions of
actors and may have direct effects on their investment decisions (Rogge
and Schleich, 2018).
4.1.3. Institutional effects
The institutional structure of the socio-technical system includes
laws, rules, and regulations. Accordingly, policy mix change can be
considered as part of institutional change. However, the mix will also
interact with the wider institutional structure it is situated in, which can
influence its effects on socio-technical change, and may limit its capa-
city to achieve policy objectives. Policy mix change may instigate re-
configurations of these wider aspects of the institutional structure
through institutional effects. This may include expanding state capa-
cities to design, implement, and evaluate policies, and to enforce
compliance, in order to make the policy mix operational (Patashnik and
Zelizer, 2009). This may for example include the capabilities of local
authorities to implement national level policy objectiv

## G-06 Huang 2019 solar water heating, attachment XZHAER4X

### PDF physical page 9
thousand USD to register a trademark and start producing SWH pro-
ducts. As one manufacturer reported,
“The year of 2009 was a crazy year. At that time, anyone who registered
a trademark could enter the market and could sell pretty well.” (Interview,
Manufacturer)
As such, many small enterprises with an informal ‘family workshop’
management style entered the industry. Large numbers of unqualified
products were produced by these small enterprises. As described by one
interviewee,
“They [small enterprises] just rushed up headlong to the rural market
and disrupted the market order. The price was down, and the quality of
products could not be guaranteed.” (Interview, Intermediary)
Problems generated by these unqualified products seriously en-
dangered the social acceptance of the SWH products that had been
established by pioneer enterprises (R.legit-R). In reaction to this chaotic
situation, many industry representatives in Shandong called for the
formulation of industry standards to restore market order. Obviously,
there was an urgent need for policy adjustments to change this situa-
tion.
Phase 3. Policy mix reconfiguration, further resource consolidation and
anchoring, and industry shakeout and concentration (2012–2016)
The last phase is characterized by the improvement of multilevel
policy mixes with more comprehensive and balanced accounts of both
urban and rural areas. The national and provincial policy mixes have
been optimized to better regulate the market with an agenda to support
the scale-up development of large manufacturers, leading to the closure
of a number of small factories and to an increase in the general industry
concentration ratio in Shandong Province.
With the termination of the HATC scheme in 2012, a series of policy
documents aimed at regulating the SWH market were published. This
move triggered an industry shakeout, and many small, unqualified
enterprises went bankrupt during this process. In September 2012, the
first mandatory national standard for the SWH industry (P.In-N) was
enacted. In this document, three different quality levels were classified
based on energy efficiency, and SWH products had to reach at least the
lowest level to be allowed to enter the market.
Additionally, in 2012, SWH products were included in another na-
tional subsidy scheme, the ‘Energy Saving Subsidy Project’ (ESSP, jie
neng hui min gong cheng), which was regarded as an alternative to the
HATC scheme. Approximately 15% of the total subsidy (26.50 billion
CNY, approximately 4.20 billion USD3
) was planned for allocation to
SWH products (P.In-N). In contrast to the low entry threshold of the
HATC scheme, enterprises participating in this project had to meet
strict entry criteria. Instead of the 92 SWH enterprises that were
awarded a tender in the first round of the HATC, only 20 enterprises
entered the first round of the ESSP, nine of which were from Shandong
(R.legit-E). This demonstrates the increased concentration of the SWH
industry both in the country and in Shandong. It is worth noting that
during the design of this policy, seminars were 

### PDF physical page 10
(primarily entrepreneurs) called for market order for further resource
mobilization. As a response, multilevel policy mixes began to emerge in
2004. In the first phase, both the urban government and the central
government played active roles in resource mobilization and anchoring,
while the provincial government played a relatively more passive role
and acted mostly as a follower. On the one hand, urban initiatives in-
formed policymaking at the provincial level; on the other hand, the
provincial government followed the national emphasis on the devel-
opment of the SWH industry. Therefore, the vertical interaction of
policy mixes in this phase exhibits both top-down (state-to-province)
and bottom-up (city-to-province) patterns (Fig. 5, phase 1). The inter-
active mechanism remains unidirectional, with the provincial govern-
ment being the main recipient of influences.
In the second phase, a leap forward in policymaking at the national
level (the HATC scheme) and corresponding policy mixes at lower le-
vels significantly reversed the steady and healthy development that
occurred during the previous phase. Although a large rural market was
opened up, an uneven development of resources was induced, as
manifested by the massive inflow of financial investment on the one
hand and the stagnation or even decrease in technology innovation and
legitimacy on the other. The observed interaction at this stage occurred
mainly through a unidirectional, top-down mechanism (state to pro-
vince to city) (Fig. 5, phase 2), which indicates that when there is a
sudden change in national priorities, the central government can play a
dominant and decisive role in shaping (or reshaping) the direction of
policymaking and implementation at lower levels of governance.
Moreover, from the components of policy mixes, it can be seen that
national policy instruments are often complemented by corresponding
measures for policy implementation at lower governance levels, while
initiatives of policymaking are largely absent. In other words, the role
played by lower-level governments in this phase was more of policy
practitioners than of policy makers, which results in a relatively lower
comprehensiveness of multilevel policy mixes.
In the last phase, a process of policy learning and reconfiguration is
observed. Adjusted multilevel policy arrangements elevated the
threshold of market entry, which encouraged the concentration of
varied resources in large manufacturers. National-level policy adjust-
ments on the one hand were made possible with inputs from lower-level
governments and on the other hand provided instructions for adjust-
ments to provincial and urban policy mixes. These interactions re-
present a mechanism of vertical policy learning, which, unlike previous
phases, showed a bidirectional pattern and eventually formed a feed-
back loop (Fig. 5, phase 3). There is clearly a growing comprehen-
siveness of multilevel policy mixes, in which policy strategies are de-
signed with clearer objectives and plans, and various policy instruments
enable the operationalization of these

## G-04 Pan and Yu 2024, attachment QQA8G6JF

### PDF physical page 6
Energy Economics 132 (2024) 107334
6
4.2. Variable construction
4.2.1. Independent variable
In this study, the key explanatory variable is a dummy variable, Did,
which is the interaction item of Time and Pilot. Pilot takes a value of 1 for
the firms located in China's ETS pilots, and 0 otherwise. Time takes a
value of 1 for the first implementation year for the ETS and subsequent
years, and 0 otherwise. Specifically, the variable Did is defined as fol­
lows: If a firm is located in a pilot region where the carbon market
operates that year, Did takes a value of 1; otherwise, Did takes a value of
0.
The carbon markets in eight pilot regions of China were launched at
different times: Shenzhen in June 2013, Beijing in November 2013,
Tianjin, Shanghai, and Guangdong in December 2013, Hubei in April
2014, Chongqing in June 2014, and Fujian in December 2016. Although
the actual operation of several carbon markets commenced toward the
end of the year, preparatory work such as carbon emissions data
reporting and verification typically took place several months in
advance. Following the signal from these preparatory activities, firms
would make decisions to adapt to the policy. As a result, the ETS had
already started to impact the treatment group within those respective
years. We consider the year in which each carbon market began oper­
ation as the starting point of the policy intervention. Specifically, we
select 2013, 2014, and 2016 to respectively represent the first imple­
mentation years for the ETS in the corresponding pilot regions.
4.2.2. Dependent variable
The dependent variable is firm relocation, which refers to the
transfer of production to other regions to reduce costs or seek cooper­
ation. Several forms of firm relocation are distinguished, with a common
distinction made between complete relocation and partial relocation
(Schmenner, 1980; Knoben, 2011). Research on complete relocation
mostly revolves around economic agglomeration or relocation motives.
In these studies, the methods used to measure relocation mainly include
setting a dummy variable for whether firms relocate or not (Brouwer
et al., 2004; Barbieri et al., 2022), calculating the number of firms
moving in or out of regions (Erickson and Wasylenko, 1980; Rupasingha
and Marré, 2020), and counting the total number of local firms (Wu
et al., 2023). In addition to committing to emission reductions, firms
subject to the ETS may conduct a complete or partial relocation. How­
ever, under government supervision, a complete relocation of regulated
firms seems unlikely in practice, even for those with a higher risk of
carbon leakage. Martin et al. (2014a) found no industry in which com­
plete relocation was within the 95% confidence interval. Therefore, we
aim to measure partial relocation by these firms as a means of evaluating
the domestic carbon leakage through the relocation channel.
A growing body of relevant literature has employed indirect or direct
methods to measure carbon leakage through relocation. One stream of
research employs economic indicators, such as trade flows, ind

## G-04 Fischer Qu and Goulder NBER, attachment 5L6RLS9M

### PDF physical page 2
Rate-Based Emissions Trading with Overlapping Policies: Insights from Theory and an Application
to China
Carolyn Fischer, Chenfei Qu, and Lawrence H. Goulder
NBER Working Paper No. 33197
November 2024
JEL No. O38, Q48, Q52, Q58
ABSTRACT
Jurisdictions employing emissions trading systems (ETSs) to control emissions often utilize other
environmental or energy policies as well, including policies to support renewable energy and
reduce energy consumption. Interactions with these other policies lead to different outcomes from
what might be predicted by examining the policies separately. The prior literature considering
policy interactions has focused mainly on the case where the ETS is cap and trade. This paper
extends the literature by examining the outcomes under a wide range of ETSs (including several
forms of tradable performance standards) and overlapping policies (including various renewable
subsidies and electricity consumption taxes). An analytical model demonstrates that the impacts of
overlapping policies on allowance prices, emissions, and electricity output depend critically on the
nature of the ETS. A numerical general equilibrium model tailored to China’s economy explores
the implications for the cost-effectiveness of emissions reductions. Results indicate that
overlapping policies that reduce cost-effectiveness under cap and trade can significantly enhance
cost-effectiveness under tradable performance standards. The model predicts that under the current
and planned designs for China’s ETS, which sets differentiated tradable performance standards for
emitters, implementing renewable portfolio standards and accounting for indirect emissions from
electricity consumption are both beneficial. Together they can reduce the cost of achieving the
national emissions target by 20-30 percent over the interval 2020-2035. Transitioning to uniform
benchmarks for emitting power generators could save another 10-15 percent. The findings highlight
the importance of coordinating the designs of emissions trading systems with the overlapping
policies.
Carolyn Fischer
World Bank Group
1818 H Street, NW
Washington, DC 20433
and Resources for the Future, and CESifo
contact@example.invalid
Chenfei Qu
Tsinghua University
contact@example.invalid
Lawrence H. Goulder
Department of Economics
Landau Economics Building 328
Stanford University
Stanford, CA 94305
and NBER
contact@example.invalid
An online appendix is available at http://www.nber.org/data-appendix/w33197

## G-01 Wu et al. 2022 Cities, attachment F3JRQFFG

### PDF physical page 11
Cities 120 (2022) 103469
10
running a thermal power plant is much higher than a solar panel
project, since the tax of solar panel companies can be exempted as
specified in the policy. Once such conflict happens, there will be a
reluctance among departments to promote the energy projects
(CD03, 2018).
In Yangzhou a more subtle tension between GDP growth and energy
transition was identified. As an officer stated, “Renewable energy pro­
jects (e.g., photovoltaic projects) normally need a large area of land,
which other departments would also like to use for more GDP growth-
driven industries, for example, real estate development from the plan­
ning department” (YZ02, 2018).
With regard to balancing energy ambitions with other key societal
interests, it is more onerous to identify priorities. This is true not only for
us as researchers, but also within local governments. We observed in­
creases in conflicts between energy and other interests that are currently
difficult to manage. To illustrate, in Yangzhou expanding the photo­
voltaic industry can result in housing demolition, which “leads to
problems such as reluctance of resettlement or compensation allocation”
(YZ05, 2018). Also, wind turbines can produce noise pollution and,
although there is no pollution at all for solar power generation itself, the
process of producing silicon panels has a heavy pollution load.
Currently, as was illustrated by one of our interviewees, there are
limited conflict resolution strategies: “If there is no effective communi­
cation mechanism to get consensus on energy issues, such conflicts be­
tween governmental departments can always stall the process of project
implementation” (YZ03, 2018). In the meantime, neither Chengdu nor
Yangzhou has formal procedures or mechanisms in place for resolving
conflicts between departmental interests or for determining relative
priorities. Rather, both rely on either informal discussions (e.g., private
meetings) or power relations (i.e. resort to a higher authority). As an
officer in Chengdu planning department stated, “If there are conflicting
departmental interests that cannot be solved by departments them­
selves, then we often report the issue to the executive committee of LCC
project. The final decision will be made by vice mayors or the mayor”
(CD06, 2018).
On a positive note, our respondents in both cities nevertheless
acknowledge an increase in the importance of energy ambitions and low
carbon development in recent years. Although Chengdu and Yangzhou
continue to prioritise other economic or political objectives, nowadays
energy issues are clearly seen as valuable. In Chengdu, “even district and
county-level governments often come to us, trying to get professional
advice on how to deal with the energy transition, and nothing like this
ever happened two or three years ago” (CD02, 2018). Respondents in
Yangzhou referred to national policies urging for energy transition and
indicated them as important signals that impact local political aware­
ness and also activate other departments to think about energy as an
issue. In bo

### PDF physical page 12
Cities 120 (2022) 103469
11
As such, there is no facilitation of learning-by-doing and capacity
building between governmental departments and no open and objective
evaluation and feedback mechanism. Energy transition in both cities is
little more than implementing national targets by sectors (or de­
partments) and a well meant but ineffective effort by the DRC to pro­
mote a local integrated effort. A shared view on a citywide energy
transition is missing. To summarize succinctly in the words of a
respondent:
Low carbon city development or energy transition has an integrated
nature, which involves multiple aspects. We are now impatient for
the success of developing low-carbon city and only simply consider
and implement it from our own departmental perspectives. Instead, a
deeper and overall consideration of what kind of city can be known
as low-carbon, and how to systematically make the city use less en­
ergy is not there yet (CD02, 2018).
5. Discussion and conclusion
Energy transition is certainly gaining importance throughout China.
However, our two city cases both clearly demonstrate that policy inte­
gration at the local level is not self-evident. Interestingly, although the
LCC and NEDC projects have different organisational set-ups and goals,
there was little indication that such differences impact our findings. Our
findings do indicate that in Chengdu problems to convince and engage
other organisational were mostly an issue between the DRC and other
departments, while in Yangzhou this was also already an issue within
the DRC. This did not, however, result in much differences in the process
of policy integration, the issues encountered or the outcomes. Hence,
even though the LCC project has a broader policy goal (i.e. low carbon
and sustainability) that is supposed to be supported by various policy
sectors and departments; it turns out that all other relevant departments
in both cities (e.g., transportation, industry, housing) still simply
consider both cases as stand-alone projects solely the responsibility of
the municipal DRC. The result is that, although Yangzhou even lacks a
degree of ownership even within the DRC, pursuing shared visions,
cooperation and integrated policy development is similarly absolute in
Chengdu as in Yangzhou.
A central explanatory factor for both cases is the lack of a shared
vision and approach to energy transition across various municipal de­
partments. For one, non-energy departments foremost comply with
central government targets related to energy through implementing
sectoral policies. Even the LCC and NEDC projects are not considered as
overarching responsibilities. This also follows from the organisation in
both cities, where the local DRC, and in Yangzhou, even the energy
department within the DRC are responsible. Other departments can
hardly be incentivised, as there are no existing supportive policies or
(financial) stimuli to convince them to join forces with the DRC. Instead,
both Yangzhou and Chengdu depend on voluntarism and the convincing
power of the DRC or mayor-level officials when pursuing i

## G-01 Lo and Castan Broto 2019, attachment D5CRNJE7

### PDF physical page 11
10
specific funding tied to the PVPA. Instead, the central government wanted local governments
1
to use funds earmarked for poverty alleviation to support the PVPA. North County was a
2
national level poverty county and therefore received significant funding from the central
3
government in support of its poverty alleviation activities. However, the funds earmarked for
4
poverty alleviation were tightly controlled by the poverty office, who refused to release the
5
funds to support the PVPA. With no other source of funding, the energy office had to limit
6
the scale of the project, as well as request the contracted PV developers to help secure a loan
7
from the bank, and to pay back the loan from the income generated by the solar power
8
stations. This approach further reduced the ability of PVPA to support the poor.
9
Another contradiction made obvious during the experimentation in North County was the
10
conflicts between the energy office and the forestry office over land use. PV is land-intensive
11
and the central government had explicitly forbidden the conversion of productive farmland
12
into PV stations. In North County, during site selection, the energy office made sure that the
13
PV stations were built on non-farmed land, such as saline-alkaline land. However, a large
14
tract of the land had been classified as wetland of national significance and, therefore, was
15
under the jurisdiction of the forestry office. Nevertheless, the local forestry office was not
16
consulted during the site selection process, and after it found out that some PV stations were
17
built on wetland designated as nationally significant, it ordered the PV stations to be
18
removed. As a result of the removal, the villagers stopped receiving PVPA income, and they
19
received no information or guarantee on whether they would ever get a new PV station. Land
20
conflicts affected future projects as well. The village officials informed us that it became very
21
difficult to build new PV stations because of the objection from the forestry office. Lack of
22
enrolment of the Forestry Office at the earlier stages of the programme had further
23
consequences for the future development of the PVPA.
24
6. Contradictions and consequences
25
The contradictions of top-down and bottom-up politics discussed above eventually shaped the
26
possibilities of local experimentation in North County. The local energy office, as the lead
27
PVPA experimenter, was placed in a difficult situation. On the one hand, it needed to fulfill
28
the central government’s goal of quickly installing PV to ensure that impoverished
29
households would receive 3000 RMB per year, and on the other hand, it needed to design and
30
implement the experimentation plan without the support of the other local bureaucracies,
31
especially the poverty office.
32
Despite the difficulties, the energy office was able to move quickly. A company was
33
promptly set up by the energy office to manage the projects and handle the tendering
34
procedure, although the village collectives would be the official owners of t

## G-02 Li et al. 2026 dual pilot, attachment VMRPBDAS

### PDF physical page 7
·
１
９
４
· 科 研 管 理 ２
０
２
６年
表 ４ 行业竞争和地区经济发展的异质性分析
Ｔ
ａ
ｂ
ｌ
ｅ
４Ｈ
ｅ
ｔ
ｅ
ｒ
ｏ
ｇ
ｅ
ｎ
ｅ
ｉ
ｔ
ｙａ
ｎ
ａ
ｌ
ｙ
ｓ
ｉ
ｓ
ｏ
ｆ
ｉ
ｎ
ｄ
ｕ
ｓ
ｔ
ｒ
ｙｃ
ｏ
ｍｐ
ｅ
ｔ
ｉ
ｔ
ｉ
ｏ
ｎａ
ｎ
ｄｒ
ｅ
ｇ
ｉ
ｏ
ｎ
ａ
ｌ
ｅ
ｃ
ｏ
ｎ
ｏ
ｍｉ
ｃ
ｄ
ｅ
ｖ
ｅ
ｌ
ｏ
ｐ
ｍｅ
ｎ
ｔ
变量
（
１
） （
２
） （
３
） （
４
）
行业竞争程度
Ｇ
Ｉ
Ｐ
高 低
Ｇ
Ｕ
Ｐ
高 低
（
５
） （
６
） （
７
） （
８
）
经济发展水平
Ｇ
Ｉ
Ｐ
高 低
Ｇ
Ｕ
Ｐ
高 低
ｄ
ｉ
ｄ ０
．
０
５
５
４
 ０
．
０
５
５
７ ０
．
０
４
８
７ ０
．
０
３
５
４ ０
．
１
１
６
４


 ０
．
０
３
２
２ ０
．
１
０
４
２


 ０
．
０
０
１
５
（
０
．
０
３
１
９
） （
０
．
０
３
４
８
） （
０
．
０
３
１
２
） （
０
．
０
３
３
５
） （
０
．
０
３
５
９
） （
０
．
０
３
５
７
） （
０
．
０
３
３
５
） （
０
．
０
３
４
５
）
ｃ
ｏ
ｎ
ｓ －
７
．
１
６
３
５



－
５
．
１
０
２
６



－
６
．
２
６
３
４



－
４
．
７
２
３
１



－
６
．
６
８
７
７



－
５
．
２
７
７
９



－
５
．
９
１
１
５



－
４
．
８
３
０
８



（
０
．
６
６
４
０
） （
０
．
６
０
１
７
） （
０
．
６
４
６
６
） （
０
．
５
７
４
５
） （
０
．
５
７
９
１
） （
０
．
６
３
５
５
） （
０
．
５
５
７
０
） （
０
．
６
０
２
７
）
控制变量 是 是 是 是 是 是 是 是
固定效应 是 是 是 是 是 是 是 是
样本 １
７２
２
１ １
６７
３
１ １
７２
２
１ １
６７
３
１ １
８９
８
８ １
７５
３
３ １
８９
８
８ １
７５
３
３
调整的 Ｒ
２
０
．
７
２
０
０ ０
．
７
２
５
０ ０
．
６
８
０
０ ０
．
７
０
１
０ ０
．
７
２
４
０ ０
．
６
５
２
０ ０
．
６
９
３
０ ０
．
６
２
０
０
系数差异 Ｐ值 ０
．
０
０
０
０ ０
．
０
０
０
０ ０
．
０
０
０
３ ０
．
０
０
０
１
２
．
６ 协同效应分析
本小节进一步验证“
双试点”
政策能否实现“
１＋
１＞
２
”
的协同创新效应，
并探讨如何通过政策叠加实现协同效益
的最大化。首先，
考虑知识产权示范城市与低碳城市单个
试点实施的政策效应。结果如表 ５所示，
低碳城市试点政
策显著促进企业实质性创新和策略性创新，
而知识产权示
范城市试点政策的政策效应相对较小，
更多促进企业实质
性创新提升。原因在于，
低碳城市试点政策不仅需要企业
加强绿色技术投入，
同样要求企业应用绿色技术实现环保
目标；
而知识产权示范城市试点政策侧重于对实际研发成
果的保护，
对绿色策略创新的激励作用并不明显。
其次，
考虑将“
双试点”
与单个试点的政策效应进行
对比，
具体做法如下［
２
６
］
：
剔除在研究时段内未成为试点的
样本，
将接受“
双试点”
政策支持的企业作为处理组，
仅接
受单一政策支持的企业作为控制组，
重新对式（
１
）
进行回
归。结果如表 ６第（
１
）
和（
２
）
列所示，
ｄ
ｉ
ｄ
的估计系数显著
为正，
表明相较于单个政策的实施，
“
双试点”
政策对企业
绿色创新能力的积极冲击更为有效，
验证了政策间的协同
效应。
同时，
检验“
双试点”
政策实施对不同类型“
单试点”
政策实施的冲击是否具有异质性，
具体做法如下：
在剔除
所有未成为试点的样本的基础上，
再剔除仅实施低碳城市
试点政策的样本，
以实施“
双试点”
政策的样本为处理组，
仅实施知识产权示范城市试点政策的样本为控制组，
重新
对式（
１
）
进行回归。同理，
对低碳城市试点政策与“
双试
点”
政策对比的样本进行设置。结果如表 ６第（
３
）
至（
６
）
列所示，
在低碳城市建设的基础上，
知识产权示范城市实
施对企业绿色创新的激励作用得到较大提升。
表 ５ 知识产权示范城市和低碳城市单试点政策效应
Ｔ
ａ
ｂ
ｌ
ｅ
５ Ｐ
ｏ
ｌ
ｉ
ｃ
ｙｅ
ｆ
ｆ
ｅ
ｃ
ｔ
ｓ
ｏ
ｆ
ｓ
ｉ
ｎ
ｇ
ｌ
ｅ
ｐ
ｉ
ｌ
ｏ
ｔ
ｐ
ｒ
ｏ
ｊ
ｅ
ｃ
ｔ
ｓ
变量
（
１
） （
２
）
知识产权示范城市
Ｇ
Ｉ
Ｐ Ｇ
Ｕ
Ｐ
（
３
） （
４
）
低碳城市
Ｇ
Ｉ
Ｐ Ｇ
Ｕ
Ｐ
ｄ
ｉ
ｄ ０
．
０
３
３
９
 ０
．
０
２
０
７ ０
．
０
３
３
３


０
．
０
２
６
８

（
０
．
０
１
７
９
） （
０
．
０
１
７
０
） （
０
．
０
１
６
４
） （
０
．
０
１
５
５
）
ｃ
ｏ
ｎ
ｓ －
４
．
８
１
１
７



－
４
．
２
８
５
０



－
５
．
２
２
６
６



－
４
．
５
８
７
７



（
０
．
３
） （
０
．
３
１
４
８
） （
０
．
３
０
４
７
） （
０
．
２
９
０
２
）
控制变量 是 是 是 是
固定效应 是 是 是 是
样本 １
９
６
９
０ １
９
６
９
０ ２
２
２
９
０ ２
２
２
９
０
调整的 Ｒ
２
０
．
６
３
１
０ ０
．
６
０
０
０ ０
．
６
９
０
０ ０
．
６
６
０
０
表 ６ 单试点与双试点的政策效应对比
Ｔ
ａ
ｂ
ｌ
ｅ
６ Ｃ
ｏ
ｍｐ
ａ
ｒ
ｉ
ｓ
ｏ
ｎｏ
ｆ
ｐ
ｏ
ｌ
ｉ
ｃ
ｙｅ
ｆ
ｆ
ｅ
ｃ
ｔ
ｓ
ｂ
ｅ
ｔ
ｗ
ｅ
ｅ
ｎｓ
ｉ
ｎ
ｇ
ｌ
ｅ
ｐ
ｉ
ｌ
ｏ
ｔ
ａ
ｎ
ｄｄ
ｏ
ｕ
ｂ
ｌ
ｅ
ｐ
ｉ
ｌ
ｏ
ｔ
ｐ
ｒ
ｏ
ｇ
ｒ
ａ
ｍｓ
变量
（
１
） （
２
）
单个试点政策总效应与
“
双试点”
政策协同对比
Ｇ
Ｉ
Ｐ Ｇ
Ｕ
Ｐ
（
３
） （
４
）
知识产权示范城市与
“
双试点”
政策协同对比
Ｇ
Ｉ
Ｐ Ｇ
Ｕ
Ｐ
（
５
） （
６
）
低碳城市与
“
双试点”
政策协同对比
Ｇ
Ｉ
Ｐ Ｇ
Ｕ
Ｐ
ｄ
ｉ
ｄ ０
．
０
６
８
４



０
．
０
５
５
６

 ０
．
０
５
１
３
 ０
．
０
３
６
８ ０
．
０
６
６
６


０
．
０
６
０
５


（
０
．
０
２
６
１
） （
０
．
０
２
４
６
） （
０
．
０
２
７
５
） （
０
．
０
２
６
２
） （
０
．
０
２
７
５
） （
０
．
０
２
６
１
）
ｃ
ｏ
ｎ
ｓ －
６
．
５
１
２
２



－
５
．
８
０
２
９



－
６
．
７
３
８
０



－
６
．
０
４
２
８



－
６
．
５
６
４
６



－
５
．
８
８
９
１



（
０
．
４
８
５
３
） （
０
．
４

### PDF physical page 8
第 ９期 李小胜，
胡建炳，
宋马林：
知识产权保护、
环境规制协同对企业绿色创新的影响研究 ·
１
９
５
·
最后，
考虑政策实施顺序对协同效应的影响，
具体做
法如下：
仅保留双试点城市中先成为知识产权示范城市的
样本，
重新对式（
１
）
进行回归，
并对先成为低碳城市的样
本作相同处理。回归结果如表 ７所示，
先实施低碳城市再
实施知识产权示范城市试点政策能够最大化二者间的协
同作用。原因在于，
低碳政策为绿色创新提供了明确需求
导向，
在低碳城市政策有效提高市场和企业环保意识的背
景下，
实施知识产权示范城市试点政策，
能够对企业创新
成果进行保护，
并促进绿色技术的快速转化与应用。
表 ７ 政策实施顺序对比
Ｔ
ａ
ｂ
ｌ
ｅ
７ Ｃ
ｏ
ｍｐ
ａ
ｒ
ｉ
ｓ
ｏ
ｎｏ
ｆ
ｐ
ｏ
ｌ
ｉ
ｃ
ｙｉ
ｍｐ
ｌ
ｅ
ｍｅ
ｎ
ｔ
ａ
ｔ
ｉ
ｏ
ｎｓ
ｅ
ｑ
ｕ
ｅ
ｎ
ｃ
ｅ
变量
（
１
） （
２
）
先实施知识产权
示范城市试点政策
Ｇ
Ｉ
Ｐ Ｇ
Ｕ
Ｐ
（
３
） （
４
）
先实施低碳城市
试点政策
Ｇ
Ｉ
Ｐ Ｇ
Ｕ
Ｐ
ｄ
ｉ
ｄ ０
．
０
０
５
０ ０
．
０
１
０
９ ０
．
０
５
７
８

０
．
０
６
７
４


（
０
．
０
２
９
３
） （
０
．
０
２
８
４
） （
０
．
０
３
４
９
） （
０
．
０
３
４
３
）
ｃ
ｏ
ｎ
ｓ －
７
．
４
７
５
５



－
６
．
７
２
９
０



－
５
．
９
５
７
６



－
５
．
５
０
７
２



（
０
．
４
９
６
９
） （
０
．
４
７
７
３
） （
０
．
６
４
２
２
） （
０
．
６
２
８
７
）
控制变量 是 是 是 是
固定效应 是 是 是 是
样本 ７
９
８
２ ７
９
８
２ ５
５
４
３ ５
５
４
３
调整的 Ｒ
２
０
．
６
９
４
０ ０
．
６
６
３
０ ０
．
７
１
５
０ ０
．
６
７
７
０
３ 主要研究结论及政策启示
３
．
１ 研究结论
本文立足 ２
０
０
７
—２
０
２
２年我国上市企业面板数据，
采
用渐进双重差分模型实证考察“
双试点”
政策协同对企业
绿色创新的影响，
主要研究结论如下：
（
１
）
“
双试点”
政策有效推动企业绿色创新能力提升，
且政策效果显著优于单一政策实施。此外，
政策实施顺序
也会影响政策间的协同效应。具体而言，
一方面，
环境规
制会产生遵循成本效应，
推动企业绿色技术需求增长；
而
知识产权保护能够提升创新收益预期，
保障绿色技术供给
的“
量质齐升”
。二者从需求端、
供给端形成政策合力，
有
助于绿色技术的广泛应用。另一方面，
低碳城市政策先行
有助于明确绿色转型方向，
激发创新动能；
其后叠加知识
产权保护政策，
有利于巩固创新成果、
增强企业信心，
实现
协同增效。既有文献多聚焦于单一政策工具对绿色技术
创新的影响，
缺乏对不同政策工具组合方式与协同路径的
系统性探讨。本文揭示了知识产权保护与环境规制政策
在“
创新供给端
环保需求端”
两端的协同机制，
拓展了绿
色技术政策组合的理论视角，
并为后续政策的优化和制定
提供更具科学性的理论支持。
（
２
）
“
双试点”
政策主要通过加强高管认知、
优化研发
资源配置和改善地区法治，
进而驱动企业绿色创新。具体
而言，
“
双试点”
政策能够提升高管对绿色发展的认知水
平，
引导高管聚焦于绿色技术的长期收益与战略意义，
为
企业创新活动提供更加充足的资金支持和技术资源，
进而
激发企业绿色创新动力。同时，
政策协同有助于明确绿色
创新成果权益界定，
严格监管知识产权流转，
为创新成果
提供强有力的权益保障。既有文献普遍忽略了管理层决
策与法治环境对企业创新行为的关键影响。本文从“
管
理层认知—企业资源配置—区域法治环境”
循序构建“
双
试点”
政策影响绿色创新活动的具体框架，
不仅丰富了绿
色创新的微观行为动因理论，
也为理解政策激励如何穿透
组织边界、
嵌入企业决策提供了系统性机制视角，
弥补了
既有研究对管理层决策逻辑与制度外部性考察的不足。
（
３
）
“
双试点”
政策在不同企业下的实施效果存在异
质性，
高媒体关注、
无环保背景、
处于高竞争行业和经济发
达地区的企业对政策更为敏感。具体而言，
受媒体关注的
企业更容易受到社会舆论和公众监督的压力，
迫使企业更
加重视绿色创新与可持续发展。其次，
缺乏环保背景的企
业由于意识不足、
基础薄弱，
面临环境规制政策时必须加
快绿色技术研发与应用，
以适应绿色发展需求。此外，
从
事绿色创新活动同样需要竞争提供动力以及经济基础作
为支撑。本文从“
企业内部治理和外部关注
行业竞争
地
区经济基础”
多维度对政策异质性效应进行全面考察，
有
助于丰富和拓展不同条件下实现政策协同效应的相关研
究，
并为精准推动企业绿色转型、
优化差异化政策支持路
径提供重要现实指导与决策依据。
３
．
２ 政策启示
第一，
深化知识产权保护与环境规制政策间的协同作
用，
释放制度叠加效能。首先，
政府应加强对试点政策协
同的统筹规划，
加强部门间沟通与协调，
保障政策信息互
通与资源整合，
引导地方政府制定符合本地特色的协同推
进细则，
同时鼓励地方政府积极探索创新协同模式，
助力
企业绿色创新能力持续升级与经济社会绿色可持续发展。
其次，
科学设计政策实施路径，
合理安排政策先后次序。
优先推动低碳城市政策落地，
激发地方绿色转型动能，
并
在此基础上，
强化知识产权保护体系建设，
巩固前期绿色
创新成果并推动其广泛应用，
以全面释放多个试点政策的
协同创新潜能。
第二，
重视管理层认知、
研发资源配置及执法环境对
政策协同效应实现与企业绿色创新能力提升的重要作用。
首先，
构建针对高管的政策培训体系，
促进管理层对绿色
创新战略的深入理解和积极采纳。其次，
强化研发资源配
置，
通过财政补贴、
税收优惠等激励措施，
鼓励企业加大在
绿色技术领域的研发投入，
降低企业的研发成本和风险，
助力企业在绿色技术上取得突破。最后，
优化当地法治环
境，
加强环保与知识产权保护监管力度，
构建完善且严格
的环境规制与知识产权保护监管体系，
避免企业通过“
漂
绿”
应对环保需求，
倒逼企业真正投身于绿色创新。
第三，
推进因地制宜、
因企施策的差异化策略，
提升政
策适应性与覆盖广度。根据地区经济基础与产业结构差
异，
制定精准化政策实施方案。在企业层面，
可以充分借
