
import math

import pygame as pg

import Entity
import Item
class Player(Entity.Entity):

    def __init__(self, x:int, y:int,spriteGroup:pg.sprite.Group, maxHealth:float=100, baseDmg:float=10, atkSpd:float=1.0, movespd:float = 200, sprintMul:float= 1.9): # type: ignore
        global global_player_instance #set up global_player_instance to point to this player
        
        if global_player_instance is not None: #type: ignore
            global_player_instance.destroy()
        
        global_player_instance = self
        super().__init__(x, y, spriteGroup, maxHealth, renderHealthBar=True) # type: ignore #call the entities base init function so we dont need to re-implement that logic here
        self.baseDmg = baseDmg
        self.atkSpd = atkSpd
        self.dashTimer = 0
        self.dashDist = 200
        self.pickup_delay = 3
        self.active_item = -1 #Item.createWeapon(Item.WeaponType.AK47, self, spriteGroup) # type: ignore
        self.movespd = movespd
        self.dash_coords = (pg.Vector2(self.rect.topleft), pg.Vector2(self.rect.topleft))
        self.sprintMul = sprintMul
        self.items = []
        self.weapon = None
        #make the player a sphere
        self.image = pg.Surface((50, 50), pg.SRCALPHA)
        pg.draw.circle(self.image, (0, 0, 255), (25, 25), 25)  # Blue color for the player
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)  
        print("Player initialized")


    def draw(self, surface:pg.Surface, debug_render:bool = False) -> None:
        super().draw(surface, debug_render)
        if debug_render: #position text for debug
            pos_text = pg.font.Font(None, 24).render(f"Pos: {self.rect.topleft}", True, (255, 255, 255))
            pos_rect = pos_text.get_rect(topleft=(10, 40))
            surface.blit(pos_text, pos_rect)
        pg.draw.line(surface, (int(255*self.dashTimer), int(255*self.dashTimer), int(255*self.dashTimer)), self.dash_coords[0], self.dash_coords[1], 10) #dash line renderer, fades to black over the dash timers time, so if you no longer see a dash line you can dash again
        

    def take_damage(self, amount:float)->None:
        if self.dashTimer > 0: #dash immunity
            print(f"[Player] Dash active, ignoring damage of {amount}.") #debug message to show dash immunity
            return
        super().take_damage(amount) #call the entity class's take_damage function becasue we dont need to re-implement logic
        print(f"[Player] Took {amount} damage. Health: {self.health}/{self.maxHealth}") #debug message
    
    def update(self, dt:float, entities:list[Entity.Entity] = []) -> None:
        if self.destroyed: #Kill the game if the player dies
            pg.quit()
        self.prev_pos = pg.Vector2(self.rect.topleft) #update previous position for dash logic and syncing
        self.pickup_delay = max(0, self.pickup_delay - dt)
        if not self.active_item <= -1: #move the active item to the player if it exists  
            active = entities[self.active_item]          
            if (isinstance(active, Item.Weapon)):
                active.rect.center = self.rect.center # type: ignore
                
                active.rotate((-math.degrees(math.atan2(self.rect.centery - pg.mouse.get_pos()[1], self.rect.centerx - pg.mouse.get_pos()[0]))+180)%360)
                if pg.mouse.get_pressed()[0]:
                    print("[Player] shooting")
                    active.use(self, entities)
        
        keys = pg.key.get_pressed() #poll input from pygame
        sprinting = keys[pg.K_LCTRL] or keys[pg.K_RCTRL] #sprint keybinds
        dash = keys[pg.K_SPACE] #dash keybind
        vector = pg.Vector2( -1 if keys[pg.K_LEFT] else 1 if keys[pg.K_RIGHT] else 0, 1 if keys[pg.K_DOWN] else -1 if keys[pg.K_UP] else 0) #fancy inline if statements to compose a vector based on up, down, left and right 


        self.rect.x = int(max(min(self.rect.x + vector.x * self.movespd * dt * (1 if not sprinting else self.sprintMul), pg.display.get_window_size()[0] - self.rect.width), 0)) #move x based on movement speed and input vector, then multiply by DT so movement speed is in px/s
        self.rect.y = int(max(min(self.rect.y + vector.y * self.movespd * dt * (1 if not sprinting else self.sprintMul), pg.display.get_window_size()[1] - self.rect.height), 0)) #same thing for Y
        if dash and self.dashTimer <= 0: #check for dashing
            vector.scale_to_length(self.dashDist) #set the vector's magnitude to the dash distance, so we can just teleport the player the vector's distance and draw a line between them
            self.dash_coords = (pg.Vector2(self.rect.topleft), pg.Vector2(self.rect.topleft) + vector) #set up the line renderer to draw the line between the coords
            self.rect.x = int(max(min(self.rect.x + vector.x, pg.display.get_window_size()[0] - self.rect.width), 0)) #teleport in the x axis
            self.rect.y = int(max(min(self.rect.y + vector.y, pg.display.get_window_size()[1] - self.rect.height), 0)) #teleport in the y axis
            self.dashTimer = 1.0  # Reset dash timer to 1 second
        else:
            self.dashTimer = max(self.dashTimer - dt, 0)  # Decrease dash timer

       
            

        global global_player_pos
        global_player_pos = pg.Vector2(self.rect.center)
        if keys[pg.K_f] and self.pickup_delay <=0: #the f key is pressed, and we can pick up an item because the delay has elapsed
            print(f"[Player] pickup valid, trying items")
            for entity in entities:
                if not isinstance(entity, Item.Item): #ignore everything that isint an item
                    continue
                if not pg.Vector2.distance_to(pg.math.Vector2(self.rect.center), pg.math.Vector2(self.rect.center)) < 25 + 25: # type: ignore; 25 is the player's radius, ignore everything outside a 50 px radius
                    print(f"[Player] pickup invalid, distance too far, index {entities.index(entity)}")
                    
                    continue 
                print("[Player] pickup valid for item, attempting pickup")
                #its an item, and the f key is pressed, and the delay has elapsed
                if self.active_item == entities.index(entity): #ignore if the item is the current active item
                    continue
                if self.active_item: 
                    active = entities[self.active_item]
                    if isinstance(active, Item.Item):
                        active.drop(self.rect.centerx, self.rect.centery)
                self.active_item = entities.index(entity.pickup(self))
                if (not isinstance(entity, Item.Weapon)):
                    #its not a weapon, so we can clear the active item beacuse its pickup method applied its affects already
                    self.active_item = -1
                self.pickup_delay = 1 #reset pickup delay
            #end of for loop
            if (self.active_item != -1 and self.pickup_delay <= 0): #if no valid items are found, but F is pressed, drop the active item
                item = entities[self.active_item]
                if (isinstance(item, Item.Item)):
                    print(f"[Player] dropping item {item.__class__.__name__}")
                    item.drop(self.rect.centerx, self.rect.centery)
                    self.active_item = -1
                    self.pickup_delay = 1


global_player_pos = pg.Vector2(0, 0) #set the players global position vector to zero to start, its updated in the players update function
global_player_instance:Player = None #type: ignore