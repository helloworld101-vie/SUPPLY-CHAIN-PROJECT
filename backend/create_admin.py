import asyncio
import sys
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import async_session_maker
from app.models.user import User
from app.core.security import get_password_hash

async def main():
    async with async_session_maker() as db:
        result = await db.execute(select(User).filter(User.email == "admin@scm.com"))
        user = result.scalar_one_or_none()
        
        hashed_pw = get_password_hash("admin123")
        
        if user:
            user.hashed_password = hashed_pw
            user.is_active = True
            await db.commit()
            print("Đã cập nhật mật khẩu và trạng thái cho admin@scm.com")
        else:
            new_user = User(
                full_name="Super Admin",
                email="admin@scm.com",
                hashed_password=hashed_pw,
                role="admin",
                is_active=True
            )
            db.add(new_user)
            await db.commit()
            print("Đã tạo mới tài khoản admin@scm.com")

if __name__ == "__main__":
    asyncio.run(main())
