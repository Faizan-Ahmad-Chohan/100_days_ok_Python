class User:
    def __init__ (self, identity,username ):
        self.identity=identity
        self.username=username
        self.follower=0
        self.following=0
    def follow(self,user):
        user.follower+=1
        self.following+=1


user_1=User(1,'ali')
user_2=User(2,'asad')
user_1.follow(user_2)
print(user_1.username,"  : following :",user_1.follower)
print(user_1.username,"  : follower :",user_1.following)
print(user_2.username," : following: ",user_2.follower)
print(user_2.username," : follower : ",user_2.following)
        
