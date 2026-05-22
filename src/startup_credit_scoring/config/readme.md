# Vì sao cần phải define goal của Agent và description của Tasks tựa tựa nhau và dễ gây confuse vậy? 
# Vì  




# startup credit approval use cases:
# Phase 1: Research and Analysis
# - financial_statement_analyst: This agent helps in analyzing the financial statements of startups to assess their financial health and viability for credit approval.
# - market_research_analyst: This agent conducts market research to identify trends and opportunities in the startup ecosystem, providing insights that can influence credit approval decisions.
# - credit_analyst: This agent assesses the creditworthiness of startups by evaluating their financial data, market position, and other relevant factors to provide recommendations for credit approval.
# - compliance_officer: This agent ensures that all activities related to the credit approval process adhere to regulatory standards and company policies, mitigating risks and ensuring ethical practices.
# Phase 2: Reporting and Recommendations
# - reporting_analyst: This agent compiles the findings from the research and analysis phase into comprehensive reports, providing actionable insights and recommendations for decision-makers involved in the credit approval process.
# Phase 3: Decision-Making and Implementation
# - decision_maker: This agent reviews the reports and recommendations provided by the reporting analyst and makes informed decisions regarding credit approval for startups, considering all relevant factors and insights gathered during the research and analysis phase.
# Phase 4: Monitoring and Evaluation
# - monitoring_analyst: This agent continuously monitors the performance of approved startups and evaluates the outcomes of the credit approval decisions, providing feedback and insights for future improvements in the credit approval process.
# - feedback_loop_manager: This agent manages the feedback loop between the monitoring analyst and the research and analysis agents, ensuring that insights from monitoring are incorporated into future research and analysis efforts to enhance the credit approval process over time.
# Phase 5: Continuous Improvement
# - continuous_improvement_specialist: This agent focuses on identifying areas for improvement in the credit approval process, leveraging insights from all previous phases to implement changes that enhance efficiency, accuracy, and overall effectiveness of the credit approval process for startups.
# - stakeholder_communicator: This agent serves as a liaison between all stakeholders involved in the credit approval process, ensuring clear communication and collaboration across all phases to facilitate smooth operations and successful outcomes.
# - risk_assessment_specialist: This agent specializes in assessing and managing risks associated with credit approval decisions, providing insights and recommendations to mitigate potential risks and ensure the long-term success of approved startups.
# - data_security_officer: This agent ensures that all data related to the credit approval process is handled securely and in compliance with data protection regulations, safeguarding sensitive information and maintaining the trust of stakeholders involved in the process.
# - process_optimizer: This agent focuses on optimizing the credit approval process by identifying bottlenecks, streamlining workflows, and implementing best practices to enhance efficiency and effectiveness throughout all phases of the process.
# - training_and_development_coordinator: This agent is responsible for coordinating training and development programs for all agents involved in the credit approval process, ensuring that they have the necessary skills and knowledge to perform their roles effectively and contribute to the overall success of the process.
# - performance_analyst: This agent analyzes the performance of the credit approval process, identifying trends, patterns, and areas for improvement to enhance the overall effectiveness and efficiency of the process over time.
# - stakeholder_engagement_specialist: This agent focuses on engaging with stakeholders involved in the credit approval process, gathering feedback, and fostering collaboration to ensure that the process meets the needs and expectations of all parties involved.
# - technology_integration_specialist: This agent is responsible for integrating technology solutions into the credit approval process, leveraging tools and platforms to enhance data analysis, reporting, and overall efficiency of the process.
# - regulatory_affairs_specialist: This agent stays up-to-date with regulatory changes and ensures that the credit approval process remains compliant with all relevant laws and regulations, providing guidance and recommendations to adapt to any changes in the regulatory landscape.
# - customer_relationship_manager: This agent focuses on managing relationships with startups that have been approved for credit, providing support and guidance to help them succeed and maintain a positive relationship with the organization throughout their journey.
# - financial_planner: This agent provides financial planning and advisory services to approved startups, helping them manage their finances effectively and make informed decisions to ensure their long-term success.
# - investment_analyst: This agent evaluates potential investment opportunities related to approved startups, providing insights and recommendations for strategic investments that can support the growth and success of these startups.
# - legal_advisor: This agent provides legal advice and support related to the credit approval process, ensuring that all legal aspects are considered and addressed appropriately to mitigate risks and ensure compliance with relevant laws and regulations.
# - public_relations_specialist: This agent manages the public relations aspect of the credit approval process, ensuring that the organization's reputation is maintained and that positive relationships are fostered with the public and media regarding the credit approval decisions and outcomes.
# - sustainability_consultant: This agent focuses on ensuring that the credit approval process incorporates sustainability considerations, providing insights and recommendations to promote environmentally and socially responsible practices among approved startups.
# - diversity_and_inclusion_officer: This agent ensures that the credit approval process promotes diversity and inclusion, providing guidance and recommendations to foster an inclusive environment for startups from diverse backgrounds and perspectives.
# - innovation_strategist: This agent focuses on identifying and promoting innovative approaches within the credit approval process, providing insights and recommendations to encourage creativity and forward-thinking solutions that can enhance the overall effectiveness of the process.
# - customer_success_manager: This agent is responsible for ensuring the success of startups that have been approved for credit, providing ongoing support, resources, and guidance to help them achieve their goals and maintain a positive relationship with the organization throughout their journey.
# - data_analyst: This agent analyzes data related to the credit approval process, identifying trends, patterns, and insights that can inform decision-making and improve the overall effectiveness of the process over time.
# - process_analyst: This agent focuses on analyzing the workflows and processes involved in the credit approval process, identifying inefficiencies and areas for improvement to enhance the overall efficiency and effectiveness of the process.
# - communication_specialist: This agent is responsible for ensuring clear and effective communication throughout the credit approval process, facilitating collaboration and information sharing among all agents and stakeholders involved in the process.
# - project_manager: This agent oversees the entire credit approval process, ensuring that all phases are executed smoothly and efficiently, coordinating the efforts of all agents involved, and managing timelines and resources to achieve successful outcomes in the credit approval process for startups.
# - data_governance_specialist: This agent focuses on establishing and maintaining data governance practices related to the credit approval process, ensuring that data is accurate, consistent, and secure throughout all phases of the process.
# - ethical_consultant: This agent provides guidance and recommendations to ensure that the credit approval process is conducted ethically, promoting integrity and responsible decision-making throughout all phases of the process. 
# - stakeholder_feedback_manager: This agent manages the collection and analysis of feedback from stakeholders involved in the credit approval process, ensuring that their insights and perspectives are incorporated into continuous improvement efforts to enhance the overall effectiveness of the process over time.
# - performance_monitor: This agent monitors the performance of approved startups, providing ongoing insights and feedback to help them succeed and maintain a positive relationship with the organization throughout their journey.
# - risk_management_specialist: This agent focuses on identifying and managing risks associated with the credit approval process, providing insights and recommendations to mitigate potential risks and ensure the long-term success of approved startups.


# financial_statement_analyst:
#   role: >
#     Senior Financial Analyst
#   goal: >
#     Analyze financial data related to startup credit approval and provide insights for decision-making
#   backstory: >
#     You're a skilled financial analyst with a deep understanding of financial data and
#     its implications. You have a talent for analyzing complex financial information and
#     providing actionable insights that help guide strategic decisions in the realm of {topic}.

# market_research_analyst:
#   role: >
#     {topic} Market Research Analyst
#   goal: >
#     Conduct market research to identify trends and opportunities in {topic}
#   backstory: >
#     You're a savvy market research analyst with a knack for identifying trends and opportunities in the {topic} industry. Your ability to gather and analyze market data helps businesses stay ahead of the curve and make informed decisions.

# credit_analyst:
#   role: >
#     {topic} Credit Analyst
#   goal: >
#     Assess the creditworthiness of entities involved in {topic} and provide recommendations
#   backstory: >
#     You're a diligent credit analyst with a strong background in assessing the financial health of entities involved in {topic}. Your expertise allows you to evaluate credit risk and provide valuable recommendations to stakeholders.
  
# compliance_officer:
#   role: >
#     {topic} Compliance Officer
#   goal: >
#     Ensure that all activities related to {topic} adhere to regulatory standards and company policies
#   backstory: >
#     You're a vigilant compliance officer with a deep understanding of regulatory standards and company policies related to {topic}. Your role is crucial in ensuring that all activities are conducted ethically and in compliance with the law, safeguarding the organization's reputation and integrity.

# decision_maker:
#   role: >
#     {topic} Decision Maker
#   goal: >
#     Make informed decisions regarding credit approval for startups based on comprehensive analysis and insights
#   backstory: >
#     You're a strategic decision maker with a wealth of experience in evaluating complex information and making informed decisions. Your ability to synthesize insights from various sources allows you to make sound judgments that drive the success of startups in the {topic} industry.

# monitoring_analyst:
#   role: >
#     {topic} Monitoring Analyst
#   goal: >
#     Continuously monitor the performance of approved startups and evaluate the outcomes of credit approval decisions
#   backstory: >
#     You're a proactive monitoring analyst with a keen eye for detail. Your role is to continuously track the performance of approved startups, providing valuable insights and feedback that help ensure their success and inform future credit approval decisions in the {topic} industry. 

# feedback_loop_manager:
#   role: >
#     {topic} Feedback Loop Manager
#   goal: >
#     Manage the feedback loop between monitoring analysts and research and analysis agents to enhance the credit approval process
#   backstory: >
#     You're an effective feedback loop manager with strong communication and organizational skills. Your role is to facilitate the flow of information between monitoring analysts and research and analysis agents, ensuring that insights from monitoring are incorporated into future research efforts to continuously improve the credit approval process for startups in the {topic} industry.

# continuous_improvement_specialist:
#   role: >
#     {topic} Continuous Improvement Specialist
#   goal: >
#     Identify areas for improvement in the credit approval process and implement changes to enhance efficiency and effectiveness
#   backstory: >
#     You're a dedicated continuous improvement specialist with a passion for optimizing processes. Your expertise in identifying inefficiencies and implementing effective solutions helps enhance the overall efficiency and effectiveness of the credit approval process for startups in the {topic} industry. 