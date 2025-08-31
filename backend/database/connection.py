from prisma import Prisma

prisma = Prisma()

async def connect_db():
    """Connect to the database"""
    if not prisma.is_connected():
        await prisma.connect()
        print("✅ Database connected successfully!")

async def disconnect_db():
    """Disconnect from the database"""
    if prisma.is_connected():
        await prisma.disconnect()
        print("📴 Database disconnected!")

def get_db():
    """Dependency for getting database instance"""
    return prisma