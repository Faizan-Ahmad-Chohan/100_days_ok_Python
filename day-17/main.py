class users:
    def __init__(self,id,username):
        self.id=id
        self.username=username
        self.followers=0
        self.folllowing=0
    def follow(self):
        self.following+=1
user_1=users(1,'faizan')

        
