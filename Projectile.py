from typing import Callable

import pygame as pg

import Entity
import Item
class Projectile(Entity.Entity):
    def __init__(self, x:int, y:int, radius:int, dir:pg.Vector2, speed:float, attack:Callable[[Entity.Entity], None], sprite:pg.Surface = pg.Surface((50,50), pg.SRCALPHA), isPlayer:bool = False): # type: ignore
        import main
        super().__init__(x,y, main.foreground_sprites) # type: ignore
        self.dir = dir.normalize()  # Ensure the direction vector is normalized
        self.speed = speed
        self.attack = attack
        self.radius = radius
        self.isPlayer = isPlayer
        self.image = sprite
        if (self.image == pg.Surface((50,50), pg.SRCALPHA)):
            pg.draw.circle(self.image, (255,255,255), (25, 25), 25)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)  
        
        
    def draw(self, surface: pg.Surface, debug_render: bool = False) -> None:
        super().draw(surface, debug_render)
        surface.blit(self.image, self.rect)

   

    def update(self, dt:float, entities:list[Entity.Entity] = []) ->None:
        super().update(dt, entities)
        import Player
        # self.dir = (pg.Vector2(Player.Player.GetInstance().rect.center) - pg.Vector2(self.rect.center)).normalize()  # Update direction towards the player
        # wall collision checks
        if self.rect.x > pg.display.get_window_size()[0] or self.rect.x < 0 or self.rect.y > pg.display.get_window_size()[1] or self.rect.y < 0:
            self.destroy()
            return
        for entity in entities:
            if (isinstance(entity, Projectile)): #ignore projectiles
                continue
            if pg.Vector2.distance_to(pg.Vector2(self.rect.center), pg.Vector2(entity.rect.center)) > self.radius: #ignore things too far
                continue
            if (isinstance(entity, Player.Player) and self.isPlayer): #ignore the player in entity checks if its the player that shot
                continue
            if (isinstance(entity, Item.Item)): #ignore items
                continue
            import boss
            if (isinstance(entity, boss.Boss) and not self.isPlayer): #if it came from the boss, and it hits the boss, ignore it
                continue
            self.attack(entity) #damage whatever it hit if it passes all those checks
            self.destroy() #kill the projectile after it has attacked
                
        self.rect.x += int(self.dir.x * self.speed * dt)
        self.rect.y += int(self.dir.y * self.speed * dt)
        #print(f"[Projectile] Position: {self.rect.center}, Direction: {self.dir}, Speed: {self.speed}, Delta Time: {dt}, Player Distance: {pg.Vector2.distance_to(pg.math.Vector2(self.rect.center), pg.math.Vector2(Player.global_player_pos))}")  # type: ignore

def spawn(x:int, y:int, dir:pg.Vector2, vel:float, attackfunc:Callable[[Entity.Entity], None], entities:list[Entity.Entity], color:pg.Color = pg.Color(255,255,255), isPlayer:bool = False) -> None: # type: ignore
    proj:Projectile = Projectile(x,y,10, dir, vel, attackfunc, color, isPlayer)
    print(f"[Projectile] Spawned at {proj.rect.center} with direction {proj.dir} and speed {proj.speed}")
    entities.append(proj)