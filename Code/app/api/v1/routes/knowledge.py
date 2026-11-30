from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Request, Query
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select, func, or_, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies.authorization import AnyBusinessRoleContext, ProcessorOrAdminContext
from app.database.session import get_db
from app.core.response import success_response
from app.core.errors import AppError
from app.models.knowledge import KnowledgeArticle as Article, KnowledgeVote as Vote
from app.models.category import Category
from app.repositories.audit_repository import append_audit

router = APIRouter(prefix="/knowledge", tags=["Knowledge Base"])
DB = Annotated[AsyncSession, Depends(get_db)]

class ArticleInput(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    content: str = Field(min_length=10, max_length=20000)
    category_id: int | None = None
    status: Literal["DRAFT", "PUBLISHED", "ARCHIVED"] = "DRAFT"
    @field_validator("title", "content", mode="before")
    @classmethod
    def trim(cls, v):
        return v.strip() if isinstance(v, str) else v

def admin(ctx):
    return "ADMIN" in ctx.user.role_codes

def serialize(a):
    return dict(id=a.id,title=a.title,content=a.content,category_id=a.category_id,author_id=a.author_id,status=a.status,views=a.views)

def result(request, data):
    return success_response(request, data=data, message="Thao tác thành công.")

async def get_article(session, article_id, lock=False):
    stmt=select(Article).where(Article.id==article_id)
    if lock: stmt=stmt.with_for_update()
    a=await session.scalar(stmt)
    if not a: raise AppError(404,"KB_NOT_FOUND","Không tìm thấy bài viết.")
    return a

@router.get("")
async def listing(request: Request, context: AnyBusinessRoleContext, session: DB, q: str=Query("",max_length=200), category_id: int|None=None, manage: bool=False):
    stmt=select(Article)
    if manage and admin(context): pass
    elif manage and "PROCESSOR" in context.user.role_codes: stmt=stmt.where(Article.author_id==context.user.user_id)
    else: stmt=stmt.where(Article.status=="PUBLISHED")
    if q.strip():
        term=q.strip()
        stmt=stmt.where(or_(Article.title.icontains(term,autoescape=True),Article.content.icontains(term,autoescape=True)))
    if category_id is not None: stmt=stmt.where(Article.category_id==category_id)
    rows=(await session.scalars(stmt.order_by(Article.views.desc(),Article.id.desc()).limit(100))).all()
    return result(request,[{k:v for k,v in serialize(a).items() if k!="content"} for a in rows])

@router.get("/{article_id}")
async def detail(article_id:int, request:Request, context:AnyBusinessRoleContext, session:DB):
    a=await get_article(session,article_id,True)
    if a.status!="PUBLISHED" and not (admin(context) or ("PROCESSOR" in context.user.role_codes and a.author_id==context.user.user_id)):
        raise AppError(404,"KB_NOT_FOUND","Không tìm thấy bài viết.")
    if a.status=="PUBLISHED": a.views+=1
    count=await session.scalar(select(func.count()).select_from(Vote).where(Vote.article_id==a.id))
    voted=await session.get(Vote,(a.id,context.user.user_id)) is not None
    data=serialize(a)|dict(helpful=count,voted=voted)
    await session.commit()
    return result(request,data)

async def save(request,context,session,payload,a=None):
    old=serialize(a) if a else None
    if not admin(context):
        if payload.status!="DRAFT" or (a and (a.author_id!=context.user.user_id or a.status!="DRAFT")):
            raise AppError(403,"FORBIDDEN_ACTION","Chỉ được chỉnh sửa bản nháp của mình.")
    if payload.category_id is not None and not await session.get(Category,payload.category_id):
        raise AppError(400,"KB_CATEGORY_INVALID","Danh mục không tồn tại.")
    if a is None:
        a=Article(author_id=context.user.user_id,views=0,**payload.model_dump());session.add(a)
    else:
        for k,v in payload.model_dump().items(): setattr(a,k,v)
    await session.flush()
    data=serialize(a)
    await append_audit(session,action_code="KB_ARTICLE_UPDATED" if old else "KB_ARTICLE_CREATED",entity_type="KNOWLEDGE_ARTICLE",entity_id=a.id,actor_user_id=context.user.user_id,old_value=old,new_value=data)
    await session.commit()
    return result(request,data)

@router.post("")
async def create(request:Request,payload:ArticleInput,context:ProcessorOrAdminContext,session:DB):
    return await save(request,context,session,payload)

@router.put("/{article_id}")
async def edit(article_id:int,request:Request,payload:ArticleInput,context:ProcessorOrAdminContext,session:DB):
    return await save(request,context,session,payload,await get_article(session,article_id,True))

@router.post("/{article_id}/helpful")
async def helpful(article_id:int,request:Request,context:AnyBusinessRoleContext,session:DB):
    a=await get_article(session,article_id,True)
    if a.status!="PUBLISHED": raise AppError(404,"KB_NOT_FOUND","Không tìm thấy bài viết.")
    if not await session.get(Vote,(a.id,context.user.user_id)):
        session.add(Vote(article_id=a.id,user_id=context.user.user_id))
    await session.commit()
    return result(request,{"voted":True})
