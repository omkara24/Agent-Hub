
from sqlalchemy.orm import Session

from app.database.models import Agent
from app.schemas.agent import AgentCreate


class AgentManager:

    @staticmethod
    def register_agent(db: Session, agent_data: AgentCreate):

        existing_agent = db.query(Agent).filter(
            Agent.name == agent_data.name
        ).first()

        if existing_agent:
            raise ValueError("Agent already registered")

        new_agent = Agent(
            name=agent_data.name,
            description=agent_data.description,
            category=agent_data.category,
            is_active=1
        )

        db.add(new_agent)
        db.commit()
        db.refresh(new_agent)

        return new_agent

    @staticmethod
    def get_all_agents(db: Session):

        return db.query(Agent).order_by(Agent.id).all()

    @staticmethod
    def get_agent_by_id(db: Session, agent_id: int):

        return db.query(Agent).filter(
            Agent.id == agent_id
        ).first()

    @staticmethod
    def deactivate_agent(db: Session, agent_id: int):

        agent = AgentManager.get_agent_by_id(db, agent_id)

        if not agent:
            return None

        agent.is_active = 0

        db.commit()
        db.refresh(agent)

        return agent
