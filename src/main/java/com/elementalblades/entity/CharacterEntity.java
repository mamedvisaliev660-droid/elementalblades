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
