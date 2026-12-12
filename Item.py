import enum
from typing import Callable
import pygame as pg

import Entity
# import Projectile

class ItemType(enum.Enum):
    HEALTH = 0
    DAMAGE = 1
    SPEED = 2
    WEAPON = 3

class Item(Entity.Entity):
    def __init__(self, x:int, y:int, spriteGroup:pg.sprite.Group, onPickup:Callable[['Item',Entity.Entity], None]): # type: ignore
        super().__init__(x, y, spriteGroup) # type: ignore
        self.onPickup = onPickup
        self.image.fill((255, 255, 0))  # Yellow color for the item
        self.destroy_timer = 15 #kill the item after 15 seconds

    def update(self, dt:float, entities:list[Entity.Entity] = []) -> None:
        super().update(dt, entities)
        if (self.destroy_timer <=0):
            self.destroy()
        else:
            self.destroy_timer = max(0, self.destroy_timer-dt)
        
    def pickup(self, player:Entity.Entity) -> 'Item':
        self.onPickup(self,player)
        return self
    def drop(self, x:int, y:int) -> None:
        self.rect.center = (x, y)
    def use(self, player:Entity.Entity, entities:list[Entity.Entity]) -> None:
        print(f"[Item] {self.__class__.__name__} used by {player.__class__.__name__} at position {player.rect.center}.")


class WeaponType(enum.Enum):
    AK47 = 0
    BLUELASER = 1
    DEAGLE = 2,
    FIREPLASMA = 3
    GLOCK19 = 4
    HQPLASMA = 5
    LEVERACTION = 6
    M1911 = 7
    MAGNUM = 8
    MINIUZI = 9
    RAYGUN = 10
    PISTOL = 11
    SHOTGUN = 12
    SAWEDOFF = 13
    SNIPER = 14
class WeaponStats:
    def __init__(self, damage:int, attack_speed:float, onShoot:Callable[['Weapon',list[Entity.Entity], Entity.Entity], None] = lambda weapon, entities, shooter: Weapon.default_on_shoot(weapon, entities, shooter), range:int = 500, ammo:int = 30, bullet_speed:int = 900, bulletSpawner:Callable[['Weapon',int, int, pg.Vector2, float, Callable[[Entity.Entity], None], list[Entity.Entity]], None] = lambda x, y, dir, vel, onHit, entities: WeaponStats.default_bullet_spawner(x, y, dir, vel, onHit, entities)):
        self.damage = damage
        self.attack_speed = attack_speed
        self.onShoot = onShoot
        self.range = range
        self.ammo = ammo
        self.bullet_speed = bullet_speed
        self.bulletSpawner = bulletSpawner

    @staticmethod
    def default_bullet_spawner(x:int, y:int, dir:pg.Vector2, vel:float, attackfunc:Callable[[Entity.Entity], None], entities:list[Entity.Entity]) ->None:
        import Projectile
        import main
        Projectile.spawn(x, y, dir, vel, attackfunc, entities,main.foreground_sprites, color, True) # type: ignore


class Weapon(Item):
    _weapon_stats:dict[WeaponType, WeaponStats] = {
        WeaponType.AK47: WeaponStats(damage=15, attack_speed=.1, bullet_speed=900, range=500, bulletSpawner=lambda wpn, x, y, dir, vel, onHit, entities: Weapon.ak47_bulletSpawner(wpn, x, y, dir, vel, onHit, entities), onShoot=lambda weapon, entities, shooter: Weapon.ak47_onShoot(weapon, entities, shooter)),
        WeaponType.BLUELASER: WeaponStats(damage=100, attack_speed=1.5, bullet_speed=1200, range=800, bulletSpawner=lambda wpn, x, y, dir, vel, onHit, entities: WeaponStats.default_bullet_spawner(x, y, dir, vel, onHit, entities), onShoot=lambda weapon, entities, shooter: Weapon.default_on_shoot(weapon, entities, shooter)),
        WeaponType.DEAGLE: WeaponStats(damage=20, attack_speed=0.8),
    }
    #all of these must add up to 1.0, or else the rarity system will be broken
    _weapon_rarities:dict[WeaponType, float] = {
        WeaponType.AK47: 1.0

    }
    _weapon_sprites:dict[WeaponType, dict[str, pg.Surface]] = {
        WeaponType.AK47: {
            "weapon":pg.image.load("assets/AK-47.png"),
            "bullet":pg.image.load("assets/AK-47.png")},  # Placeholder surface
    }
    @staticmethod
    def get_weapon_stats(weaponType:WeaponType) -> WeaponStats:
        return Weapon._weapon_stats[weaponType]

    #weapon constructors for each gun, their onShoot and bulletSpawner methods
    @staticmethod
    def ak47_onShoot(weapon:'Weapon',entities:list[Entity.Entity], shooter:Entity.Entity) ->None:
        print(f"[Weapon] AK47 onShoot called by {shooter.__class__.__name__}.")
        weapon_stats = Weapon.get_weapon_stats(weapon.weaponType)
        weapon_stats.bulletSpawner(shooter.rect.centerx, shooter.rect.centery, pg.Vector2(pg.mouse.get_pos()) - pg.Vector2(shooter.rect.center), weapon_stats.bullet_speed, lambda tgt: Entity.Attack.defaultApply(Entity.Attack(weapon_stats.damage, weapon_stats.attack_speed, Entity.AtkSource.SHARP, weapon_stats.range), tgt, entities), entities)
    @staticmethod
    def ak47_bulletSpawner(weapon:Weapon, x:int, y:int, dir:pg.Vector2, vel:float, attackfunc:Callable[[Entity.Entity], None], entities:list[Entity.Entity]) ->None: # type: ignore
        import Projectile
        bullet_tex = Weapon._weapon_stats[]
        Projectile.spawn(x, y, dir, vel, attackfunc, entities, (255,255,255), True) # type: ignore
    
    def __init__(self, x:int, y:int, spriteGroup:pg.sprite.Group, weaponType:WeaponType, onPickup:Callable[[Item,Entity.Entity], None]): # type: ignore
        super().__init__(x, y, spriteGroup=spriteGroup, onPickup=onPickup) # type: ignore
        self.weaponType = weaponType
        self.image.fill((0, 255, 255))  # Cyan color for the weapon
        self.image = Weapon._weapon_sprites[weaponType]["weapon"]  # Set the image based on weapon type
        self.bullet_image = Weapon._weapon_sprites[weaponType]["bullet"]
        self.og_image = self.image
        self.held = False
        self.shot_timer = 0
        

    def update(self, dt:float, entities:list[Entity.Entity] = []) ->None:
        super().update(dt, entities)
        self.shot_timer = max(0, self.shot_timer - dt) #decriment shot timer
        if (self.held):
            self.destroy_timer = 15 #prevent it from being destroyed if held



    def pickup(self, player:Entity.Entity)->'Weapon':
        #super().onPickup(player) #disable the superclass's pickup method so this object doesnt get destroyed
        self.held = True
        print(f"[Weapon] {self.weaponType.name} picked up by {player.__class__.__name__} at position {player.rect.center}.")
        return self
    def use(self, player:Entity.Entity, entities:list[Entity.Entity]) -> None:
        if not (self.shot_timer <=0):
            return #dont shoot if the shot timer hasnt elapsed
        stats = self._weapon_stats[self.weaponType]
        atk = Entity.Attack(stats.damage, stats.attack_speed, Entity.AtkSource.SHARP, 1000)
        stats.bulletSpawner(player.rect.centerx, player.rect.centery,pg.Vector2(pg.mouse.get_pos()) - pg.Vector2(player.rect.center), stats.bullet_speed,lambda tgt: Entity.Attack.defaultApply(atk, tgt, entities), entities)
        self.shot_timer = stats.attack_speed
    @staticmethod
    def default_on_shoot(weapon:'Weapon',entities:list[Entity.Entity], shooter:Entity.Entity) ->None:
        print(f"[Weapon] Default onShoot called by {shooter.__class__.__name__}.")
        if not (weapon.shot_timer <=0): #dont make the weapon shoot once per frame
            return
        weapon_stats = Weapon.get_weapon_stats(weapon.weaponType)
        weapon_stats.bulletSpawner(shooter.rect.centerx, shooter.rect.centery, pg.Vector2(pg.mouse.get_pos()) - pg.Vector2(shooter.rect.center), weapon_stats.bullet_speed, lambda tgt: Entity.Attack.defaultApply(Entity.Attack(weapon_stats.damage, weapon_stats.attack_speed, Entity.AtkSource.SHARP, weapon_stats.range), tgt, entities), entities)
        weapon.shot_timer = weapon_stats.attack_speed


def spawn(x:int, y:int, entities:list[Entity.Entity], type:ItemType, spriteGroup:pg.sprite.Group) -> None: # type: ignore
    def pickup(item:Item, player:Entity.Entity):
        print(f"[Item] Picked up by {player.__class__.__name__} at position {player.rect.center}.")
     
    item = None
    if (type == ItemType.WEAPON):
        print(f"[Item] Spawning a weapon.")
        item = Weapon(x, y, spriteGroup, WeaponType.AK47, lambda item, p: print(f"[Weapon] Picked up by {p.__class__.__name__} at position {p.rect.center}."))
    else:
        item = Item(x, y,spriteGroup, pickup)
    
    entities.append(item)
def createWeapon(weaponType:WeaponType, player:Entity.Entity, spriteGroup:pg.sprite.Group) -> Weapon: # type: ignore
    return Weapon(player.rect.centerx, player.rect.centery, spriteGroup, weaponType, lambda item, p: print(f"[Weapon] Picked up by {p.__class__.__name__} at position {p.rect.center}."))