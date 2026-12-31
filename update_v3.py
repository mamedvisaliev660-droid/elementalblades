import json, os, re, struct, sys, zlib

if not os.path.exists("build.gradle"):
    sys.exit("Запусти скрипт из папки проекта (где лежит build.gradle)")

J = "src/main/java/com/elementalblades/"
R = "src/main/resources/"
A = R + "assets/elementalblades/"

def write(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.lstrip().encode("utf-8"))

# ==================== JAVA ====================
write(J + "ElementalBlades.java", r'''
package com.elementalblades;

import com.elementalblades.registry.ModCharacters;
import com.elementalblades.registry.ModItems;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(ElementalBlades.MOD_ID)
public class ElementalBlades {

    public static final String MOD_ID = "elementalblades";

    public ElementalBlades() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ModItems.ITEMS.register(bus);
        ModCharacters.ENTITIES.register(bus);
        ModCharacters.ITEMS.register(bus);
        bus.addListener(ModCharacters::createAttributes);
    }
}
''')

write(J + "entity/Hero.java", r'''
package com.elementalblades.entity;

public enum Hero {
    //       демон, HP, скорость, урон, дальность способности, перезарядка, оружие, вторая рука, костюм
    TANJIRO(false, 60, 0.32, 3, 6, 80, "tanjiro_katana", null, "tanjiro"),
    NEZUKO(false, 50, 0.36, 7, 7, 60, null, null, "nezuko"),
    ZENITSU(false, 50, 0.34, 3, 14, 90, "zenitsu_blade", null, "zenitsu"),
    INOSUKE(false, 60, 0.34, 2, 5, 70, "inosuke_blade", "inosuke_blade", null),
    RENGOKU(false, 160, 0.32, 4, 14, 100, "flame_katana", null, null),
    GIYU(false, 140, 0.32, 4, 6, 90, "water_katana", null, null),
    MITSURI(false, 120, 0.35, 3, 7, 90, "love_katana", null, "mitsuri"),
    SHINOBU(false, 90, 0.42, 1, 8, 70, "shinobu_blade", null, null),
    MUZAN(true, 400, 0.33, 12, 10, 80, null, null, null),
    AKAZA(true, 220, 0.37, 11, 6, 70, null, null, null),
    DOUMA(true, 200, 0.30, 7, 7, 90, null, null, null),
    KOKUSHIBO(true, 260, 0.32, 3, 14, 80, "kokushibo_blade", null, null),
    RUI(true, 90, 0.30, 4, 12, 70, null, null, null),
    NAKIME(true, 100, 0.25, 1, 12, 100, "demon_biwa", null, null);

    public final boolean demon;
    public final int health;
    public final double speed;
    public final double damage;
    public final double range;
    public final int cooldown;
    public final String weapon;
    public final String offhand;
    public final String armorSet;

    Hero(boolean demon, int health, double speed, double damage, double range, int cooldown,
         String weapon, String offhand, String armorSet) {
        this.demon = demon;
        this.health = health;
        this.speed = speed;
        this.damage = damage;
        this.range = range;
        this.cooldown = cooldown;
        this.weapon = weapon;
        this.offhand = offhand;
        this.armorSet = armorSet;
    }

    public String id() {
        return name().toLowerCase(java.util.Locale.ROOT);
    }
}
''')

write(J + "entity/CharacterEntity.java", r'''
package com.elementalblades.entity;

import com.elementalblades.ElementalBlades;
import net.minecraft.entity.CreatureEntity;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.HurtByTargetGoal;
import net.minecraft.entity.ai.goal.LookAtGoal;
import net.minecraft.entity.ai.goal.LookRandomlyGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.NearestAttackableTargetGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WaterAvoidingRandomWalkingGoal;
import net.minecraft.entity.effect.LightningBoltEntity;
import net.minecraft.entity.item.ArmorStandEntity;
import net.minecraft.entity.monster.IMob;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.ServerPlayerEntity;
import net.minecraft.inventory.EquipmentSlotType;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.particles.IParticleData;
import net.minecraft.particles.ParticleTypes;
import net.minecraft.particles.RedstoneParticleData;
import net.minecraft.potion.EffectInstance;
import net.minecraft.potion.Effects;
import net.minecraft.util.DamageSource;
import net.minecraft.util.Hand;
import net.minecraft.util.ResourceLocation;
import net.minecraft.util.SoundEvent;
import net.minecraft.util.SoundEvents;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.vector.Vector3d;
import net.minecraft.world.BossInfo;
import net.minecraft.world.World;
import net.minecraft.world.server.ServerBossInfo;
import net.minecraft.world.server.ServerWorld;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

public class CharacterEntity extends CreatureEntity {

    private static final RedstoneParticleData PINK = new RedstoneParticleData(1.0F, 0.4F, 0.7F, 1.4F);
    private static final RedstoneParticleData YELLOW = new RedstoneParticleData(1.0F, 0.9F, 0.1F, 1.3F);
    private static final RedstoneParticleData BLUE = new RedstoneParticleData(0.2F, 0.6F, 1.0F, 1.3F);
    private static final RedstoneParticleData RED = new RedstoneParticleData(0.9F, 0.0F, 0.05F, 1.0F);
    private static final RedstoneParticleData DARK_RED = new RedstoneParticleData(0.4F, 0.0F, 0.0F, 1.8F);

    private final Hero hero;
    private final ServerBossInfo bossBar;
    private final Set<Integer> hit = new HashSet<>();
    private int cooldown = 40;
    private int age = -1;
    private Vector3d origin = Vector3d.ZERO;
    private Vector3d dir = Vector3d.ZERO;

    public CharacterEntity(EntityType<? extends CreatureEntity> type, World world, Hero hero) {
        super(type, world);
        this.hero = hero;
        this.xpReward = hero.demon ? hero.health / 5 : 5;
        this.bossBar = hero == Hero.MUZAN
                ? new ServerBossInfo(getDisplayName(), BossInfo.Color.RED, BossInfo.Overlay.PROGRESS) : null;

        equip(EquipmentSlotType.MAINHAND, hero.weapon);
        equip(EquipmentSlotType.OFFHAND, hero.offhand);
        if (hero.armorSet != null) {
            equip(EquipmentSlotType.CHEST, hero.armorSet + "_chestplate");
            equip(EquipmentSlotType.LEGS, hero.armorSet + "_leggings");
        }

        goalSelector.addGoal(0, new SwimGoal(this));
        goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.1D, true));
        goalSelector.addGoal(6, new WaterAvoidingRandomWalkingGoal(this, 0.8D));
        goalSelector.addGoal(7, new LookAtGoal(this, PlayerEntity.class, 8.0F));
        goalSelector.addGoal(8, new LookRandomlyGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(
                this, LivingEntity.class, 10, true, false, this::isEnemy));
    }

    private void equip(EquipmentSlotType slot, String id) {
        if (id == null) {
            return;
        }
        Item item = ForgeRegistries.ITEMS.getValue(new ResourceLocation(ElementalBlades.MOD_ID, id));
        if (item != null) {
            setItemSlot(slot, new ItemStack(item));
            setDropChance(slot, 0.0F);
        }
    }

    public boolean isEnemy(LivingEntity e) {
        if (e == this || !e.isAlive() || e instanceof ArmorStandEntity) {
            return false;
        }
        if (e instanceof PlayerEntity && (((PlayerEntity) e).isCreative() || e.isSpectator())) {
            return false;
        }
        if (e instanceof CharacterEntity) {
            return ((CharacterEntity) e).hero.demon != hero.demon;
        }
        if (e == getTarget() || e == getLastHurtByMob()) {
            return true;
        }
        return hero.demon ? e instanceof PlayerEntity : e instanceof IMob;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        Entity attacker = source.getEntity();
        if (attacker instanceof CharacterEntity && ((CharacterEntity) attacker).hero.demon == hero.demon) {
            return false; // свои не бьют своих
        }
        return super.hurt(source, amount);
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean success = super.doHurtTarget(target);
        if (success && target instanceof LivingEntity) {
            LivingEntity living = (LivingEntity) target;
            double y = living.getY() + living.getBbHeight() * 0.6D;
            fx(ParticleTypes.SWEEP_ATTACK, living.getX(), y, living.getZ(), 1, 0.0D);
            if (hero == Hero.SHINOBU) {
                living.addEffect(new EffectInstance(Effects.POISON, 160, 2));
                fx(ParticleTypes.DRAGON_BREATH, living.getX(), y, living.getZ(), 20, 0.3D);
            }
            playSound(SoundEvents.PLAYER_ATTACK_STRONG, 1.0F, 1.0F);
        }
        return success;
    }

    @Override
    public void aiStep() {
        updateSwingTime();
        super.aiStep();
        if (level.isClientSide() || !isAlive()) {
            return;
        }
        if (hero.demon && hero != Hero.MUZAN && isSunBurnTick()) {
            setSecondsOnFire(8);
        }
        if (hero == Hero.MUZAN && tickCount % 10 == 0) {
            heal(2.0F);
        } else if (hero == Hero.NEZUKO && tickCount % 20 == 0) {
            heal(2.0F);
        } else if (hero.demon && tickCount % 40 == 0) {
            heal(1.0F);
        }
        if (bossBar != null) {
            bossBar.setPercent(getHealth() / getMaxHealth());
        }

        if (cooldown > 0) {
            cooldown--;
        }
        LivingEntity target = getTarget();
        if (age < 0 && cooldown == 0 && target != null && target.isAlive()
                && distanceTo(target) <= hero.range && canSee(target)) {
            start(target);
        }
        if (age >= 0) {
            animate();
            age = age >= 11 ? -1 : age + 1;
        }
    }

    private void start(LivingEntity target) {
        cooldown = hero.cooldown;
        age = 0;
        hit.clear();
        origin = position();
        dir = target.position().subtract(position()).multiply(1.0D, 0.0D, 1.0D).normalize();
        getLookControl().setLookAt(target, 30.0F, 30.0F);
        swing(Hand.MAIN_HAND);

        switch (hero) {
            case TANJIRO:
                dash(1.0D, 0.25D);
                playSound(SoundEvents.BLAZE_SHOOT, 1.0F, 0.7F);
                break;
            case NEZUKO:
                dash(0.9D, 0.5D);
                playSound(SoundEvents.FIRECHARGE_USE, 1.0F, 1.4F);
                break;
            case ZENITSU:
                flashBehind(target);
                playSound(SoundEvents.LIGHTNING_BOLT_THUNDER, 0.7F, 1.6F);
                if (target.hurt(DamageSource.indirectMagic(this, this), 14.0F)) {
                    fx(YELLOW, target.getX(), target.getY() + 1.0D, target.getZ(), 40, 0.6D);
                }
                break;
            case INOSUKE:
                dash(0.8D, 0.2D);
                playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.0F, 1.5F);
                break;
            case RENGOKU:
                playSound(SoundEvents.BLAZE_SHOOT, 1.5F, 0.5F);
                break;
            case GIYU:
                playSound(SoundEvents.TRIDENT_RIPTIDE_1, 1.0F, 0.9F);
                break;
            case MITSURI:
                playSound(SoundEvents.NOTE_BLOCK_CHIME, 2.0F, 1.4F);
                break;
            case SHINOBU:
                dash(1.3D, 0.3D);
                playSound(SoundEvents.FOX_BITE, 1.0F, 1.5F);
                break;
            case MUZAN:
                bloodLightning();
                playSound(SoundEvents.WITHER_SHOOT, 1.5F, 0.6F);
                break;
            case AKAZA:
                playSound(SoundEvents.GENERIC_EXPLODE, 0.8F, 1.3F);
                break;
            case DOUMA:
                playSound(SoundEvents.GLASS_BREAK, 1.5F, 0.6F);
                break;
            case KOKUSHIBO:
                playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 2.0F, 0.6F);
                break;
            case RUI:
                playSound(SoundEvents.WITHER_SHOOT, 0.6F, 1.8F);
                break;
            case NAKIME:
                playSound(SoundEvents.NOTE_BLOCK_BANJO, 3.0F, 0.6F);
                playSound(SoundEvents.NOTE_BLOCK_GUITAR, 3.0F, 0.8F);
                warp();
                break;
        }
    }

    private void animate() {
        Vector3d pos = position();
        double r = 1.0D + age * 0.45D;
        switch (hero) {
            case TANJIRO:
                ring(ParticleTypes.FLAME, pos, r, 1.0D, 24);
                ring(ParticleTypes.SOUL_FIRE_FLAME, pos, r * 0.6D, 0.4D + age * 0.15D, 12);
                for (LivingEntity t : strike(pos, r, 7.0F)) {
                    t.setSecondsOnFire(5);
                }
                break;
            case NEZUKO:
                ring(ParticleTypes.FLAME, pos, 1.2D, age * 0.15D, 10);
                ring(PINK, pos, 1.6D, 1.0D, 12);
                if (age % 4 == 0) {
                    fx(ParticleTypes.HEART, pos.x, pos.y + 2.0D, pos.z, 2, 0.4D);
                }
                for (LivingEntity t : strike(pos, 2.8D, 6.0F)) {
                    t.setSecondsOnFire(5);
                }
                break;
            case ZENITSU:
                line(YELLOW, origin.add(0.0D, 1.0D, 0.0D), pos.add(0.0D, 1.0D, 0.0D));
                fx(ParticleTypes.END_ROD, pos.x, pos.y + 1.0D, pos.z, 3, 0.4D);
                break;
            case INOSUKE:
                ring(ParticleTypes.CLOUD, pos, 2.0D, 0.6D + (age % 3) * 0.4D, 10);
                ring(ParticleTypes.SWEEP_ATTACK, pos, 1.8D, 1.0D, 3);
                if (age % 3 == 0) {
                    swing(age % 2 == 0 ? Hand.MAIN_HAND : Hand.OFF_HAND);
                    hit.clear();
                    for (LivingEntity t : area(pos, 3.0D)) {
                        t.invulnerableTime = 0;
                    }
                    strike(pos, 3.0D, 3.0F);
                }
                break;
            case RENGOKU: {
                Vector3d center = origin.add(dir.scale(1.0D + age * 1.2D));
                Vector3d right = new Vector3d(-dir.z, 0.0D, dir.x);
                for (int i = -8; i <= 8; i++) {
                    double s = i / 8.0D;
                    Vector3d p = center.add(right.scale(s * 3.0D)).add(dir.scale(-s * s * 1.5D));
                    fx(ParticleTypes.FLAME, p.x, p.y + 1.0D, p.z, 5, 0.2D);
                    if (i % 4 == 0) {
                        fx(ParticleTypes.LAVA, p.x, p.y + 0.3D, p.z, 1, 0.1D);
                    }
                }
                for (LivingEntity t : strike(center, 3.0D, 15.0F)) {
                    t.setSecondsOnFire(7);
                }
                break;
            }
            case GIYU:
                for (int arm = 0; arm < 3; arm++) {
                    double a = age * 0.7D + arm * Math.PI * 2.0D / 3.0D;
                    double x = pos.x + Math.cos(a) * r;
                    double z = pos.z + Math.sin(a) * r;
                    fx(ParticleTypes.SPLASH, x, pos.y + 0.5D + age * 0.15D, z, 15, 0.2D);
                    fx(ParticleTypes.BUBBLE_POP, x, pos.y + 1.0D, z, 4, 0.2D);
                    fx(ParticleTypes.BUBBLE, x, pos.y + 1.0D, z, 2, 0.2D);
                }
                ring(BLUE, pos, r, 0.2D, 20);
                for (LivingEntity t : strike(pos, r, 10.0F)) {
                    t.addEffect(new EffectInstance(Effects.MOVEMENT_SLOWDOWN, 100, 2));
                }
                break;
            case MITSURI:
                ring(ParticleTypes.HEART, pos, r * 1.2D, 1.0D, 10);
                ring(PINK, pos, r * 1.2D, 1.0D + Math.sin(age) * 0.5D, 32);
                strike(pos, r * 1.2D, 9.0F);
                break;
            case SHINOBU:
                fx(ParticleTypes.DRAGON_BREATH, pos.x, pos.y + 1.0D, pos.z, 8, 0.4D);
                for (LivingEntity t : strike(pos, 2.5D, 4.0F)) {
                    t.addEffect(new EffectInstance(Effects.POISON, 160, 2));
                }
                break;
            case MUZAN:
                ring(DARK_RED, pos, r * 1.4D, 0.4D, 32);
                ring(ParticleTypes.CRIMSON_SPORE, pos, r * 1.4D, 1.0D, 24);
                ring(ParticleTypes.SMOKE, pos, r, 0.2D, 16);
                for (LivingEntity t : strike(pos, r * 1.4D, 10.0F)) {
                    push(t, 1.8F);
                }
                break;
            case AKAZA:
                for (int ray = 0; ray < 6; ray++) {
                    double a = ray * Math.PI / 3.0D;
                    Vector3d end = pos.add(Math.cos(a) * r, 0.15D, Math.sin(a) * r);
                    line(BLUE, pos.add(0.0D, 0.15D, 0.0D), end);
                    fx(ParticleTypes.ITEM_SNOWBALL, end.x, end.y, end.z, 3, 0.2D);
                }
                for (LivingEntity t : strike(pos, r, 9.0F)) {
                    push(t, 2.0F);
                }
                break;
            case DOUMA:
                ring(ParticleTypes.CLOUD, pos, r, 0.5D, 20);
                ring(ParticleTypes.ITEM_SNOWBALL, pos, r * 0.8D, 1.2D, 20);
                for (LivingEntity t : strike(pos, r, 6.0F)) {
                    t.addEffect(new EffectInstance(Effects.MOVEMENT_SLOWDOWN, 120, 3));
                }
                break;
            case KOKUSHIBO:
                for (int wave = -2; wave <= 2; wave++) {
                    Vector3d way = dir.yRot(wave * 0.4F);
                    Vector3d center = origin.add(way.scale(1.0D + age * 1.1D));
                    Vector3d right = new Vector3d(-way.z, 0.0D, way.x);
                    for (int i = -3; i <= 3; i++) {
                        double s = i / 3.0D;
                        Vector3d p = center.add(right.scale(s)).add(way.scale(-s * s * 0.8D));
                        fx(i % 2 == 0 ? ParticleTypes.PORTAL : ParticleTypes.WITCH,
                                p.x, p.y + 1.0D, p.z, 2, 0.05D);
                    }
                    strike(center, 1.6D, 10.0F);
                }
                break;
            case RUI:
                for (int thread = -2; thread <= 2; thread++) {
                    Vector3d way = dir.yRot(thread * 0.15F);
                    Vector3d end = origin.add(way.scale(1.0D + age * 1.1D));
                    line(RED, origin.add(0.0D, 1.2D, 0.0D), end.add(0.0D, 1.0D, 0.0D));
                    for (LivingEntity t : strike(end, 1.3D, 7.0F)) {
                        t.addEffect(new EffectInstance(Effects.MOVEMENT_SLOWDOWN, 80, 3));
                    }
                }
                break;
            case NAKIME:
                ring(ParticleTypes.PORTAL, pos, r, 1.0D, 32);
                ring(ParticleTypes.DRAGON_BREATH, pos, r, 0.2D, 12);
                break;
        }
    }

    // ---------- способности ----------
    private void dash(double forward, double up) {
        setDeltaMovement(dir.x * forward, up, dir.z * forward);
    }

    private void flashBehind(LivingEntity target) {
        Vector3d behind = target.position().add(dir.scale(1.5D));
        Vector3d offset = behind.subtract(position());
        if (level.noCollision(this, getBoundingBox().move(offset))) {
            fx(ParticleTypes.END_ROD, getX(), getY() + 1.0D, getZ(), 20, 0.5D);
            teleportTo(behind.x, behind.y, behind.z);
        }
    }

    private void bloodLightning() {
        int count = 0;
        for (LivingEntity t : area(position(), 12.0D)) {
            LightningBoltEntity bolt = EntityType.LIGHTNING_BOLT.create(level);
            if (bolt != null) {
                bolt.moveTo(t.getX(), t.getY(), t.getZ());
                bolt.setVisualOnly(true); // без пожаров
                level.addFreshEntity(bolt);
            }
            t.hurt(DamageSource.indirectMagic(this, this), 8.0F);
            fx(DARK_RED, t.getX(), t.getY() + 1.0D, t.getZ(), 40, 0.5D);
            if (++count >= 3) {
                break;
            }
        }
    }

    private void warp() {
        for (LivingEntity t : area(position(), 12.0D)) {
            fx(ParticleTypes.PORTAL, t.getX(), t.getY() + 1.0D, t.getZ(), 40, 0.5D);
            if (t.hurt(DamageSource.indirectMagic(this, this), 5.0F)) {
                if (random.nextBoolean()) {
                    t.setDeltaMovement(0.0D, 1.2D, 0.0D);
                    t.hurtMarked = true;
                } else {
                    push(t, 2.5F);
                }
            }
        }
    }

    private void push(LivingEntity t, float power) {
        t.knockback(power, getX() - t.getX(), getZ() - t.getZ());
        t.hurtMarked = true;
    }

    private List<LivingEntity> area(Vector3d center, double radius) {
        AxisAlignedBB box = new AxisAlignedBB(center, center).inflate(radius, 3.0D, radius);
        return level.getEntitiesOfClass(LivingEntity.class, box,
                e -> isEnemy(e) && canSee(e));
    }

    /** Урон по области, каждого врага один раз за способность. */
    private List<LivingEntity> strike(Vector3d center, double radius, float damage) {
        List<LivingEntity> damaged = new ArrayList<>();
        for (LivingEntity t : area(center, radius)) {
            if (hit.add(t.getId()) && t.hurt(DamageSource.indirectMagic(this, this), damage)) {
                damaged.add(t);
            }
        }
        return damaged;
    }

    // ---------- частицы ----------
    private void fx(IParticleData particle, double x, double y, double z, int count, double spread) {
        ((ServerWorld) level).sendParticles(particle, x, y, z, count, spread, spread, spread, 0.02D);
    }

    private void ring(IParticleData particle, Vector3d c, double radius, double height, int points) {
        for (int i = 0; i < points; i++) {
            double a = Math.PI * 2.0D * i / points + age * 0.2D;
            fx(particle, c.x + Math.cos(a) * radius, c.y + height, c.z + Math.sin(a) * radius, 1, 0.05D);
        }
    }

    private void line(IParticleData particle, Vector3d from, Vector3d to) {
        Vector3d step = to.subtract(from);
        int points = (int) (step.length() * 3.0D) + 1;
        for (int i = 0; i <= points; i++) {
            Vector3d p = from.add(step.scale(i / (double) points));
            fx(particle, p.x, p.y, p.z, 1, 0.0D);
        }
    }

    // ---------- прочее ----------
    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.PLAYER_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.PLAYER_DEATH;
    }

    @Override
    public void startSeenByPlayer(ServerPlayerEntity player) {
        super.startSeenByPlayer(player);
        if (bossBar != null) {
            bossBar.addPlayer(player);
        }
    }

    @Override
    public void stopSeenByPlayer(ServerPlayerEntity player) {
        super.stopSeenByPlayer(player);
        if (bossBar != null) {
            bossBar.removePlayer(player);
        }
    }
}
''')

write(J + "item/CharacterEggItem.java", r'''
package com.elementalblades.item;

import com.elementalblades.entity.CharacterEntity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnReason;
import net.minecraft.item.Item;
import net.minecraft.item.ItemUseContext;
import net.minecraft.util.ActionResultType;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraft.world.server.ServerWorld;

import java.util.function.Supplier;

public class CharacterEggItem extends Item {

    private final Supplier<EntityType<CharacterEntity>> type;

    public CharacterEggItem(Supplier<EntityType<CharacterEntity>> type, Item.Properties properties) {
        super(properties);
        this.type = type;
    }

    @Override
    public ActionResultType useOn(ItemUseContext context) {
        World world = context.getLevel();
        if (world instanceof ServerWorld) {
            BlockPos pos = context.getClickedPos().relative(context.getClickedFace());
            type.get().spawn((ServerWorld) world, context.getItemInHand(), context.getPlayer(),
                    pos, SpawnReason.SPAWN_EGG, true, false);
            if (context.getPlayer() == null || !context.getPlayer().isCreative()) {
                context.getItemInHand().shrink(1);
            }
        }
        return ActionResultType.sidedSuccess(world.isClientSide());
    }
}
''')

write(J + "registry/ModCharacters.java", r'''
package com.elementalblades.registry;

import com.elementalblades.ElementalBlades;
import com.elementalblades.entity.CharacterEntity;
import com.elementalblades.entity.Hero;
import com.elementalblades.item.CharacterEggItem;
import com.elementalblades.material.ModItemTier;
import net.minecraft.entity.EntityClassification;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.MobEntity;
import net.minecraft.entity.ai.attributes.Attributes;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.item.SwordItem;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.fml.RegistryObject;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.EnumMap;
import java.util.Map;

public final class ModCharacters {

    public static final DeferredRegister<EntityType<?>> ENTITIES =
            DeferredRegister.create(ForgeRegistries.ENTITIES, ElementalBlades.MOD_ID);
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, ElementalBlades.MOD_ID);

    public static final ItemGroup TAB = new ItemGroup("elementalblades_characters") {
        @Override
        public ItemStack makeIcon() {
            return new ItemStack(ModItems.BLOOD_ART.get());
        }
    };

    private static final Map<Hero, RegistryObject<EntityType<CharacterEntity>>> TYPES =
            new EnumMap<>(Hero.class);

    static {
        for (Hero hero : Hero.values()) {
            RegistryObject<EntityType<CharacterEntity>> type = ENTITIES.register(hero.id(),
                    () -> EntityType.Builder.<CharacterEntity>of(
                                    (t, w) -> new CharacterEntity(t, w, hero), EntityClassification.CREATURE)
                            .sized(0.6F, 1.95F)
                            .clientTrackingRange(8)
                            .build(hero.id()));
            TYPES.put(hero, type);
            ITEMS.register(hero.id() + "_spawn_egg",
                    () -> new CharacterEggItem(type, new Item.Properties().tab(TAB)));
        }
        blade("zenitsu_blade", 3, -1.4F);
        blade("inosuke_blade", 1, -1.6F);
        blade("shinobu_blade", 0, -1.0F);
        blade("kokushibo_blade", 1, -2.0F);
    }

    private static void blade(String name, int damage, float speed) {
        ITEMS.register(name, () -> new SwordItem(ModItemTier.ELEMENTAL, damage, speed,
                new Item.Properties().tab(ModItemGroup.TAB)));
    }

    public static EntityType<CharacterEntity> type(Hero hero) {
        return TYPES.get(hero).get();
    }

    public static void createAttributes(EntityAttributeCreationEvent event) {
        for (Hero hero : Hero.values()) {
            event.put(type(hero), MobEntity.createMobAttributes()
                    .add(Attributes.MAX_HEALTH, hero.health)
                    .add(Attributes.MOVEMENT_SPEED, hero.speed)
                    .add(Attributes.ATTACK_DAMAGE, hero.damage)
                    .add(Attributes.FOLLOW_RANGE, 32.0D)
                    .add(Attributes.ARMOR, hero.demon ? 6.0D : 4.0D)
                    .build());
        }
    }

    private ModCharacters() {
    }
}
''')

write(J + "client/CharacterRenderer.java", r'''
package com.elementalblades.client;

import com.elementalblades.ElementalBlades;
import com.elementalblades.entity.CharacterEntity;
import com.elementalblades.entity.Hero;
import net.minecraft.client.renderer.entity.BipedRenderer;
import net.minecraft.client.renderer.entity.EntityRendererManager;
import net.minecraft.client.renderer.entity.layers.BipedArmorLayer;
import net.minecraft.client.renderer.entity.model.BipedModel;
import net.minecraft.client.renderer.entity.model.PlayerModel;
import net.minecraft.util.ResourceLocation;

public class CharacterRenderer extends BipedRenderer<CharacterEntity, PlayerModel<CharacterEntity>> {

    private final ResourceLocation texture;

    public CharacterRenderer(EntityRendererManager manager, Hero hero) {
        super(manager, new PlayerModel<>(0.0F, false), 0.5F);
        this.texture = new ResourceLocation(ElementalBlades.MOD_ID, "textures/entity/" + hero.id() + ".png");
        addLayer(new BipedArmorLayer<>(this,
                new BipedModel<CharacterEntity>(0.5F), new BipedModel<CharacterEntity>(1.0F)));
    }

    @Override
    public ResourceLocation getTextureLocation(CharacterEntity entity) {
        return texture;
    }
}
''')

write(J + "client/ClientSetup.java", r'''
package com.elementalblades.client;

import com.elementalblades.ElementalBlades;
import com.elementalblades.entity.Hero;
import com.elementalblades.registry.ModCharacters;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.client.registry.RenderingRegistry;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

@Mod.EventBusSubscriber(modid = ElementalBlades.MOD_ID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClientSetup {

    private ClientSetup() {
    }

    @SubscribeEvent
    public static void setup(FMLClientSetupEvent event) {
        for (Hero hero : Hero.values()) {
            RenderingRegistry.registerEntityRenderingHandler(ModCharacters.type(hero),
                    manager -> new CharacterRenderer(manager, hero));
        }
    }
}
''')

# ==================== КАРТИНКИ ====================
def png(path, img):
    h, w = len(img), len(img[0])
    raw = b""
    for row in img:
        raw += b"\0"
        for c in row:
            raw += b"\0\0\0\0" if c is None else bytes([c >> 16 & 255, c >> 8 & 255, c & 255, 255])
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    write(path, b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
          + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def canvas(w, h):
    return [[None] * w for _ in range(h)]

def rect(img, x, y, w, h, color):
    for j in range(y, y + h):
        for i in range(x, x + w):
            if 0 <= i < len(img[0]) and 0 <= j < len(img):
                img[j][i] = color(i, j) if callable(color) else color

WHITE, BLACK = 0xF4F4F4, 0x15151C

def checker(a, b): return lambda x, y: a if (x // 2 + y // 2) % 2 == 0 else b
def dots(a, b): return lambda x, y: b if (x % 4, y % 4) in ((1, 1), (2, 2), (0, 2)) else a
def stripes(a, b): return lambda x, y: b if x % 4 == 0 else a
def flames(x, y): return 0xD8301C if y % 12 > 7 + (x % 3) else (0xF2A023 if y % 12 > 5 + (x % 3) else WHITE)
def giyu(x, y): return 0x8E2430 if (x < 24 or 40 <= x < 44) else checker(0x2F7A55, 0xD9A32B)(x, y)

# волосы, кончики, глаза, кожа, одежда, под одеждой, штаны
HEROES = {
    "tanjiro":   (0x5A1E1A, 0x8A2A22, 0x8A1F2A, 0xF2C7A5, checker(0x2E9E6B, 0x17221D), 0x1F2233, 0x1F2233),
    "nezuko":    (0x1C1416, 0xE8702A, 0xFF6F9F, 0xF7D3BC, dots(0xEE85AA, 0xFFC9DA), 0xF7B8CC, 0x4A2430),
    "zenitsu":   (0xF7D03C, 0xF28C28, 0xC9861A, 0xF2C7A5, dots(0xF5A623, 0xFFF3C4), 0x1F2233, 0x2A2420),
    "inosuke":   (0x6E6A66, 0x4A4642, 0x2F6BFF, 0xE6B08C, 0xE6B08C, 0xE6B08C, 0x2B2F4A),
    "rengoku":   (0xF7C531, 0xD8301C, 0xE8641A, 0xF2C7A5, flames, 0x1F2233, 0x1F2233),
    "giyu":      (0x15151C, 0x2A2A44, 0x2F5FBF, 0xF2C7A5, giyu, 0x1F2233, 0x1F2233),
    "mitsuri":   (0xFF7FB0, 0x8ACB5A, 0x6FBF4A, 0xF7D3BC, WHITE, 0x1F2233, 0x1F2233),
    "shinobu":   (0x1C1420, 0x7A3FB0, 0x8A4FD0, 0xF7D3BC, dots(WHITE, 0x7FD6C8), 0x2A1F3A, 0x2A1F3A),
    "muzan":     (0x0E0E12, 0x1C1C26, 0xD81E2A, 0xF3E4DC, 0x17171E, WHITE, 0x17171E),
    "akaza":     (0xF07FA0, 0xD85A80, 0xF2D21C, 0xF0D0C4, 0x7A2A6A, 0xF0D0C4, WHITE),
    "douma":     (0xE9DDB8, 0xD8C690, 0x3FD6B0, 0xF5E1D6, stripes(0x8E1F28, 0x1A1014), 0x1A1014, 0x5A5A68),
    "kokushibo": (0x1A1018, 0x8A2A22, 0xF2C21C, 0xF0D0BC, checker(0x4A2070, 0x351650), 0x1A1420, 0x15121A),
    "rui":       (0xF4F4F8, 0xD8D8E4, 0xD81E2A, 0xF4ECEA, dots(WHITE, 0xD8D8E4), WHITE, WHITE),
    "nakime":    (0x121016, 0x1E1A28, 0x121016, 0xE8D8D4, 0x3A2A24, 0x1A1418, 0x241A18),
}

def skin(name, hair, tips, eye, flesh, cloth, inner, pants):
    img = canvas(64, 64)
    # голова
    rect(img, 0, 8, 32, 8, flesh)
    rect(img, 16, 0, 8, 8, flesh)
    rect(img, 8, 0, 8, 8, hair)
    rect(img, 0, 8, 8, 5, hair)
    rect(img, 16, 8, 8, 5, hair)
    rect(img, 24, 8, 8, 8, hair)
    rect(img, 24, 14, 8, 2, tips)
    rect(img, 8, 8, 8, 2, hair)
    rect(img, 8, 10, 1, 3, tips)
    rect(img, 15, 10, 1, 3, tips)
    for x in (10, 12, 13):
        rect(img, x, 10, 1, 1, hair)
    rect(img, 9, 12, 1, 1, WHITE)
    rect(img, 14, 12, 1, 1, WHITE)
    rect(img, 10, 12, 1, 1, eye)
    rect(img, 13, 12, 1, 1, eye)
    rect(img, 11, 14, 2, 1, 0xA8605A)

    # торс, руки, ноги
    rect(img, 20, 16, 16, 4, cloth)
    rect(img, 16, 20, 24, 12, cloth)
    rect(img, 22, 20, 4, 12, inner)
    rect(img, 16, 30, 24, 2, pants)
    for ax, ay in ((40, 16), (32, 48)):
        rect(img, ax + 4, ay, 8, 4, cloth)
        rect(img, ax, ay + 4, 16, 12, cloth)
        rect(img, ax, ay + 13, 16, 3, flesh)
    for lx, ly in ((0, 16), (16, 48)):
        rect(img, lx + 4, ly, 8, 4, pants)
        rect(img, lx, ly + 4, 16, 12, pants)
        rect(img, lx, ly + 13, 16, 3, BLACK)

    # особые приметы
    if name == "tanjiro":
        rect(img, 9, 10, 2, 1, 0xB8303A)
        for x in (4, 19):
            rect(img, x, 13, 1, 3, WHITE)
            rect(img, x, 14, 1, 1, 0xD8252B)
    if name == "nezuko":
        rect(img, 9, 14, 6, 1, 0x6FAE45)
        rect(img, 10, 14, 1, 1, 0x3F7A2A)
        rect(img, 13, 14, 1, 1, 0x3F7A2A)
    if name == "inosuke":  # маска кабана
        rect(img, 0, 8, 32, 8, hair)
        rect(img, 16, 0, 8, 8, tips)
        rect(img, 9, 11, 2, 1, eye)
        rect(img, 13, 11, 2, 1, eye)
        rect(img, 10, 13, 4, 2, 0xE8A0A0)
        rect(img, 10, 14, 1, 1, BLACK)
        rect(img, 13, 14, 1, 1, BLACK)
        rect(img, 8, 14, 1, 2, WHITE)
        rect(img, 15, 14, 1, 2, WHITE)
        rect(img, 16, 29, 24, 2, 0x8A6A45)
    if name == "muzan":  # белая шляпа на внешнем слое
        rect(img, 40, 0, 8, 8, WHITE)
        rect(img, 32, 8, 32, 2, WHITE)
        rect(img, 32, 10, 32, 1, BLACK)
    if name == "akaza":
        for x, y in ((9, 13), (14, 13), (9, 14), (14, 14), (11, 10), (12, 10)):
            rect(img, x, y, 1, 1, 0x2A3FA0)
        rect(img, 32, 52, 16, 1, 0x2A3FA0)
        rect(img, 40, 24, 16, 1, 0x2A3FA0)
    if name == "douma":
        rect(img, 13, 12, 1, 1, 0xE06FD0)
    if name == "kokushibo":  # шесть глаз
        for y in (10, 12, 14):
            rect(img, 9, y, 2, 1, 0xD81E2A)
            rect(img, 13, y, 2, 1, 0xD81E2A)
            rect(img, 10, y, 1, 1, eye)
            rect(img, 13, y, 1, 1, eye)
    if name == "rui":
        for x, y in ((9, 10), (14, 14), (8, 13), (15, 11)):
            rect(img, x, y, 1, 1, 0xD81E2A)
    if name == "nakime":
        rect(img, 8, 8, 8, 6, hair)
        rect(img, 0, 8, 8, 8, hair)
        rect(img, 16, 8, 8, 8, hair)
    png(A + "textures/entity/%s.png" % name, img)

def model(name, parent):
    write(A + "models/item/%s.json" % name, json.dumps(
        {"parent": "item/" + parent, "textures": {"layer0": "elementalblades:item/" + name}}))

def egg(name, main, spot):
    img = canvas(16, 16)
    for y in range(16):
        for x in range(16):
            ry = 6.8 if y < 9 else 5.8
            d = ((x - 7.5) / 5.2) ** 2 + ((y - 8.5) / ry) ** 2
            if d <= 1:
                if d > 0.72:
                    img[y][x] = BLACK
                elif y < 6:
                    img[y][x] = main
                else:
                    color = spot(x, y) if callable(spot) else spot
                    img[y][x] = color
    png(A + "textures/item/%s_spawn_egg.png" % name, img)
    model(name + "_spawn_egg", "generated")

def sword(name, blade, edge, guard, jagged=False):
    img = canvas(32, 32)
    for i in range(2, 10):
        rect(img, i, 31 - i, 2, 1, guard if i % 2 == 0 else BLACK)
    for i in range(11, 30):
        rect(img, i, 31 - i, 2, 1, blade)
        rect(img, i, 30 - i, 1, 1, edge)
        if jagged and i % 3 == 0:
            rect(img, i + 2, 31 - i, 1, 1, edge)
    for k in range(-3, 4):
        rect(img, 10 + k, 21 + k, 2, 1, guard)
    png(A + "textures/item/%s.png" % name, img)
    model(name, "handheld")

for name, look in HEROES.items():
    skin(name, *look)
    egg(name, look[0], look[4])

sword("zenitsu_blade", 0xF2F2F6, 0xF7D03C, 0xF5A623)
sword("inosuke_blade", 0x6A7490, 0xB8C0D8, 0x8A6A45, True)
sword("shinobu_blade", 0x8A4FD0, 0xD8B8FF, 0x7FD6C8)
sword("kokushibo_blade", 0x3A1450, 0xB04AE0, 0xD81E2A, True)

# ==================== ЛОКАЛИЗАЦИЯ ====================
NAMES = {
    "tanjiro": ("Танджиро Камадо", "Tanjiro Kamado"),
    "nezuko": ("Незуко Камадо", "Nezuko Kamado"),
    "zenitsu": ("Зеницу Агацума", "Zenitsu Agatsuma"),
    "inosuke": ("Иноске Хашибира", "Inosuke Hashibira"),
    "rengoku": ("Кёджуро Ренгоку", "Kyojuro Rengoku"),
    "giyu": ("Гию Томиока", "Giyu Tomioka"),
    "mitsuri": ("Мицури Канроджи", "Mitsuri Kanroji"),
    "shinobu": ("Шинобу Кочо", "Shinobu Kocho"),
    "muzan": ("Мудзан Кибуцуджи", "Muzan Kibutsuji"),
    "akaza": ("Аказа", "Akaza"),
    "douma": ("Доума", "Doma"),
    "kokushibo": ("Кокушибо", "Kokushibo"),
    "rui": ("Руи", "Rui"),
    "nakime": ("Накиме", "Nakime"),
}
BLADES = {
    "zenitsu_blade": ("Клинок Зеницу", "Zenitsu's Blade"),
    "inosuke_blade": ("Зазубренный клинок Иноске", "Inosuke's Jagged Blade"),
    "shinobu_blade": ("Жало Шинобу", "Shinobu's Stinger"),
    "kokushibo_blade": ("Клинок Кокушибо", "Kokushibo's Blade"),
}

for index, code in enumerate(("ru_ru", "en_us")):
    path = A + "lang/%s.json" % code
    with open(path, encoding="utf-8") as f:
        lang = json.load(f)
    lang["itemGroup.elementalblades_characters"] = "Elemental Blades: Characters"
    for key, names in NAMES.items():
        lang["entity.elementalblades." + key] = names[index]
        lang["item.elementalblades.%s_spawn_egg" % key] = ("Призыв: " if code == "ru_ru" else "Spawn: ") + names[index]
    for key, names in BLADES.items():
        lang["item.elementalblades." + key] = names[index]
    write(path, json.dumps(lang, ensure_ascii=False, indent=2))

# ==================== ВЕРСИЯ ====================
write(R + "META-INF/mods.toml", r"""
modLoader="javafml"
loaderVersion="[36,)"
license="All Rights Reserved"

[[mods]]
modId="elementalblades"
version="3.0.0"
displayName="Elemental Blades"
authors="BEKTI"
description='''
§b§lElemental Blades 3.0§r: истребители против демонов.

Клинки, костюмы и 14 персонажей.
Автор: §eBEKTI§r
'''

[[dependencies.elementalblades]]
    modId="forge"
    mandatory=true
    versionRange="[36,)"
    ordering="NONE"
    side="BOTH"

[[dependencies.elementalblades]]
    modId="minecraft"
    mandatory=true
    versionRange="[1.16.5,1.17)"
    ordering="NONE"
    side="BOTH"
""")

with open("gradle.properties", encoding="utf-8") as f:
    props = f.read()
write("gradle.properties", re.sub(r"mod_version=.*", "mod_version=3.0.0", props))

print("ГОТОВО! Версия 3.0.0 создана.")
