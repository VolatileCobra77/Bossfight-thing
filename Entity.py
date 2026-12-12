import enum
from random import Random
from typing import Callable

import pygame as pg
rnd :Random = Random()
class AtkSource(enum.Enum):
    BLUNT = 0
    MAGIC = 1
    SHARP = 2
    EXPLOSIVE = 3

class Entity(pg.sprite.Sprite):
    def __init__(self, x:int, y:int, renderLayer:pg.sprite.Group, maxHealth:float=100, renderHealthBar:bool=False): # type: ignore
        super().__init__()
        self.image = pg.Surface((50, 50))
        self.image.fill((0, 255, 0))  # Green color for the player
        self.og_image = self.image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.health = maxHealth
        self.renderBar = renderHealthBar
        if (renderHealthBar):
            self.healthBar = pg.Surface((self.rect.width, 5))
            self.healthBar.fill((50, 50, 50))  # Gray color for the health bar Background
        self.maxHealth = maxHealth
        self.destroyed = False
        renderLayer.add(self) if renderLayer is not None else None # type: ignore

    def rotate(self, angle:float) -> None:
        self.image = pg.transform.rotate(self.og_image, angle)
    
    def update(self, dt:float, entities:list['Entity'] = []) ->None:
        if self.destroyed:
            return
    
    def take_damage(self, amount:float)->None:
        self.health -= amount

        if self.health <= 0:
            self.kill()  # Remove the entity from all groups
    def draw(self, surface:pg.Surface, debug_render:bool = False)->None:
        
        #surface.blit(pg.transform.rotate(self.image, self.rotation), self.rect)
        if self.renderBar:
            health_width = max(0, self.rect.width * (self.health / self.maxHealth))
            
            self.healthBar.fill((50, 50, 50))  # Gray color for the health bar Background
            health_render = pg.Surface((health_width, 5))
            health_render.fill((255, 0, 0))  # Red color for the health bar
            self.healthBar.blit(health_render, (0, 0)) 
            surface.blit(self.healthBar, self.rect)
    def getResistence(self, source:AtkSource) ->float:
        return 1.0
    def getDodgeChance(self, source:AtkSource) ->int:
        return 1
    def destroy(self):
        self.destroyed = True
        print(f"[Entity] {self.__class__.__name__} destroyed at position {self.rect.center}.")

class Attack():
    def __init__(self, dmg:int, atkSpd:float, source:AtkSource, min_dist:int, onApply:Callable[['Attack', Entity, list[Entity]], None] = lambda atk, e, ents: Attack.defaultApply(atk, e, ents)):
        self.dmg = dmg
        self.atkSpd = atkSpd
        self.source = source
        self.enabled = False
        self.required_distance = min_dist
        self.onApply = onApply
    def enable(self):
        self.enabled = True
    def apply(self, target:Entity, entities:list[Entity]):
        self.onApply(self,target,entities)
        
    @staticmethod
    def defaultApply(source:'Attack', target:Entity, entities:list[Entity]):
        if rnd.randint(0,100) > target.getDodgeChance(source.source): #if its greater the dodge failed
            target.take_damage(source.dmg * target.getResistence(source.source))
