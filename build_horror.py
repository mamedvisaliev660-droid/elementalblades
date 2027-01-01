import os, sys, json, zlib, struct, shutil, glob

if os.path.exists('build.gradle') and 'elementalblades' in open('build.gradle', encoding='utf-8').read():
    sys.exit('Wrong repository: this is Elemental Blades')
shutil.rmtree('src', ignore_errors=True)

def write(path, text):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

def js(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, indent=2))

J = 'src/main/java/com/classhorror/'
R = 'src/main/resources/'
A = R + 'assets/classhorror/'
D = R + 'data/classhorror/'

write('settings.gradle', "rootProject.name = 'classhorror'\n")
write('gradle.properties', 'org.gradle.jvmargs=-Xmx3G\norg.gradle.daemon=false\n')
write('build.gradle', r'''
buildscript {
    repositories {
        maven { url = 'https://maven.minecraftforge.net' }
        mavenCentral()
    }
    dependencies { classpath group: 'net.minecraftforge.gradle', name: 'ForgeGradle', version: '5.1.+', changing: true }
}
apply plugin: 'net.minecraftforge.gradle'
apply plugin: 'java'
version = '1.0.0'
group = 'com.classhorror'
archivesBaseName = 'classhorror-1.16.5'
java.toolchain.languageVersion = JavaLanguageVersion.of(8)
minecraft { mappings channel: 'official', version: '1.16.5' }
dependencies { minecraft 'net.minecraftforge:forge:1.16.5-36.2.39' }
tasks.withType(JavaCompile) { options.encoding = 'UTF-8' }
jar { finalizedBy 'reobfJar' }
''')

if not os.path.exists('.github/workflows/run.yml'):
    write('.github/workflows/build.yml', '''name: build
on: [push, workflow_dispatch]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '8'
      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '7.6.4'
      - run: gradle build --no-daemon
      - uses: actions/upload-artifact@v4
        with:
          name: classhorror
          path: build/libs/*.jar
''')

write(R + 'META-INF/mods.toml', '''modLoader="javafml"
loaderVersion="[36,)"
license="All Rights Reserved"
[[mods]]
modId="classhorror"
version="1.0.0"
displayName="Class Horror"
authors="BEKTI"
description="Class Horror"
''')
js(R + 'pack.mcmeta', {"pack": {"pack_format": 6, "description": "Class Horror"}})

write(J + 'ClassHorror.java', r'''
package com.classhorror;

import net.minecraft.entity.*;
import net.minecraft.item.*;
import net.minecraft.potion.Effect;
import net.minecraft.world.gen.Heightmap;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.RegistryObject;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.*;

@Mod(ClassHorror.ID)
public class ClassHorror {
    public static final String ID = "classhorror";
    static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, ID);
    static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITIES, ID);
    static final DeferredRegister<Effect> EFFECTS = DeferredRegister.create(ForgeRegistries.POTIONS, ID);

    public static final ItemGroup TAB = new ItemGroup(ID) {
        @Override
        public ItemStack makeIcon() { return new ItemStack(JAR.get()); }
    };

    public static final RegistryObject<EntityType<Mobs.Alita>> ALITA = ENTITIES.register("alita_monster",
            () -> EntityType.Builder.<Mobs.Alita>of(Mobs.Alita::new, EntityClassification.MONSTER).sized(0.6F, 2.6F).build("alita_monster"));
    public static final RegistryObject<EntityType<Mobs.Ram>> RAM = ENTITIES.register("suleyman_ram",
            () -> EntityType.Builder.<Mobs.Ram>of(Mobs.Ram::new, EntityClassification.MONSTER).sized(0.8F, 2.3F).build("suleyman_ram"));
    public static final RegistryObject<EntityType<Mobs.Ant>> ANT = ENTITIES.register("aslan_ant",
            () -> EntityType.Builder.<Mobs.Ant>of(Mobs.Ant::new, EntityClassification.MONSTER).sized(0.5F, 0.35F).build("aslan_ant"));

    private static Item.Properties props() { return new Item.Properties().tab(TAB); }

    public static final RegistryObject<Item> JAR = ITEMS.register("teeth_jar", () -> new Item(props()));
    public static final RegistryObject<Item> GUIDE = ITEMS.register("horror_guide", () -> new ModItems.Guide(props().stacksTo(1)));
    public static final RegistryObject<Item> AMULET = ITEMS.register("silence_amulet", () -> new Item(props().stacksTo(1)));
    public static final RegistryObject<Item> TOOTH = ITEMS.register("spare_tooth", () -> new Item(props()));
    public static final RegistryObject<Item> CHITIN = ITEMS.register("aslan_chitin", () -> new Item(props()));
    public static final RegistryObject<Item> DAGGER = ITEMS.register("hunter_dagger",
            () -> new SwordItem(ItemTier.IRON, 3, -2.0F, props()));
    public static final RegistryObject<Item> ANTIDOTE = ITEMS.register("antidote", () -> new ModItems.Antidote(props().stacksTo(16)));
    static {
        ITEMS.register("alita_spawn_egg", () -> new ModItems.Egg(ALITA, props()));
        ITEMS.register("suleyman_spawn_egg", () -> new ModItems.Egg(RAM, props()));
        ITEMS.register("aslan_spawn_egg", () -> new ModItems.Egg(ANT, props()));
    }
    public static final RegistryObject<Effect> TEETH = EFFECTS.register("spare_teeth", TeethEffect::new);

    public ClassHorror() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ENTITIES.register(bus);
        ITEMS.register(bus);
        EFFECTS.register(bus);
        bus.addListener(this::attributes);
        bus.addListener(this::setup);
        MinecraftForge.EVENT_BUS.register(Events.class);
    }

    private void attributes(EntityAttributeCreationEvent e) {
        e.put(ALITA.get(), Mobs.attributes(40, 0.28, 3, 32).build());
        e.put(RAM.get(), Mobs.attributes(50, 0.25, 2, 32).build());
        e.put(ANT.get(), Mobs.attributes(4, 0.3, 0.5, 16).build());
    }

    private void setup(FMLCommonSetupEvent e) {
        Net.init();
        e.enqueueWork(() -> {
            EntitySpawnPlacementRegistry.register(ALITA.get(), EntitySpawnPlacementRegistry.PlacementType.ON_GROUND,
                    Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, Events::canSpawnBig);
            EntitySpawnPlacementRegistry.register(RAM.get(), EntitySpawnPlacementRegistry.PlacementType.ON_GROUND,
                    Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, Events::canSpawnBig);
            EntitySpawnPlacementRegistry.register(ANT.get(), EntitySpawnPlacementRegistry.PlacementType.ON_GROUND,
                    Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, Events::canSpawnAnt);
        });
    }
}
''')

write(J + 'ModItems.java', r'''
package com.classhorror;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.*;
import net.minecraft.potion.Effects;
import net.minecraft.util.*;
import net.minecraft.world.World;
import net.minecraft.world.server.ServerWorld;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.RegistryObject;

public class ModItems {
    public static class Guide extends Item {
        public Guide(Properties p) { super(p); }

        @Override
        public ActionResult<ItemStack> use(World w, PlayerEntity p, Hand hand) {
            if (w.isClientSide) DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> com.classhorror.client.Client.openBook());
            return ActionResult.success(p.getItemInHand(hand));
        }
    }

    public static class Antidote extends Item {
        public Antidote(Properties p) { super(p); }

        @Override
        public UseAction getUseAnimation(ItemStack s) { return UseAction.DRINK; }

        @Override
        public int getUseDuration(ItemStack s) { return 32; }

        @Override
        public ActionResult<ItemStack> use(World w, PlayerEntity p, Hand hand) {
            return DrinkHelper.useDrink(w, p, hand);
        }

        @Override
        public ItemStack finishUsingItem(ItemStack s, World w, LivingEntity e) {
            if (!w.isClientSide) {
                e.removeEffect(ClassHorror.TEETH.get());
                e.removeEffect(Effects.POISON);
                s.shrink(1);
            }
            return s;
        }
    }

    public static class Egg extends Item {
        private final RegistryObject<? extends EntityType<?>> type;

        public Egg(RegistryObject<? extends EntityType<?>> type, Properties p) {
            super(p);
            this.type = type;
        }

        @Override
        public ActionResultType useOn(ItemUseContext c) {
            if (c.getLevel() instanceof ServerWorld) {
                type.get().spawn((ServerWorld) c.getLevel(), c.getItemInHand(), c.getPlayer(),
                        c.getClickedPos().relative(c.getClickedFace()), SpawnReason.SPAWN_EGG, true, false);
                if (c.getPlayer() == null || !c.getPlayer().abilities.instabuild) c.getItemInHand().shrink(1);
            }
            return ActionResultType.SUCCESS;
        }
    }
}
''')

write(J + 'TeethEffect.java', r'''
package com.classhorror;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.entity.LivingEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.potion.Effect;
import net.minecraft.potion.EffectType;
import net.minecraft.util.DamageSource;

public class TeethEffect extends Effect {
    public TeethEffect() { super(EffectType.HARMFUL, 0xE8E0C0); }

    @Override
    public boolean isDurationEffectTick(int duration, int amplifier) { return duration % 30 == 0; }

    @Override
    public void applyEffectTick(LivingEntity e, int amplifier) { e.hurt(DamageSource.MAGIC, 1F); }

    @Override
    public List<ItemStack> getCurativeItems() { return new ArrayList<>(); }
}
''')

write(J + 'Mobs.java', r'''
package com.classhorror;

import net.minecraft.block.BlockState;
import net.minecraft.entity.*;
import net.minecraft.entity.ai.attributes.*;
import net.minecraft.entity.ai.goal.*;
import net.minecraft.entity.monster.MonsterEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.ServerPlayerEntity;
import net.minecraft.particles.ParticleTypes;
import net.minecraft.potion.EffectInstance;
import net.minecraft.potion.Effects;
import net.minecraft.util.*;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.IWorldReader;
import net.minecraft.world.World;

public class Mobs {
    public static AttributeModifierMap.MutableAttribute attributes(double hp, double speed, double damage, double range) {
        return MonsterEntity.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, hp)
                .add(Attributes.MOVEMENT_SPEED, speed)
                .add(Attributes.ATTACK_DAMAGE, damage)
                .add(Attributes.FOLLOW_RANGE, range);
    }

    public abstract static class Base extends MonsterEntity {
        protected Base(EntityType<? extends MonsterEntity> t, World w) { super(t, w); }

        protected double chaseSpeed() { return 1.0D; }

        @Override
        protected void registerGoals() {
            goalSelector.addGoal(0, new SwimGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, chaseSpeed(), false));
            goalSelector.addGoal(5, new WaterAvoidingRandomWalkingGoal(this, 0.8D));
            goalSelector.addGoal(6, new LookAtGoal(this, PlayerEntity.class, 10F));
            goalSelector.addGoal(7, new LookRandomlyGoal(this));
            targetSelector.addGoal(1, new HurtByTargetGoal(this));
            targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, PlayerEntity.class, true));
        }
    }

    public static class Alita extends Base {
        public Alita(EntityType<? extends MonsterEntity> t, World w) { super(t, w); }

        @Override
        public boolean doHurtTarget(Entity target) {
            boolean ok = super.doHurtTarget(target);
            if (ok && target instanceof ServerPlayerEntity) {
                ServerPlayerEntity p = (ServerPlayerEntity) target;
                p.addEffect(new EffectInstance(ClassHorror.TEETH.get(), Integer.MAX_VALUE));
                Net.flash(p);
                level.playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.SKELETON_HURT, SoundCategory.HOSTILE, 1.5F, 0.5F);
                level.playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.ZOMBIE_BREAK_WOODEN_DOOR, SoundCategory.HOSTILE, 1F, 0.5F);
            }
            return ok;
        }

        @Override
        protected SoundEvent getAmbientSound() { return SoundEvents.ZOMBIE_VILLAGER_AMBIENT; }

        @Override
        protected float getVoicePitch() { return 0.6F; }
    }

    public static class Ram extends Base {
        public Ram(EntityType<? extends MonsterEntity> t, World w) { super(t, w); }

        @Override
        protected double chaseSpeed() { return 1.35D; }

        @Override
        public void aiStep() {
            super.aiStep();
            if (level.isClientSide && (Math.abs(getX() - xo) + Math.abs(getZ() - zo)) > 0.03) {
                level.addParticle(ParticleTypes.LARGE_SMOKE, getRandomX(0.6D), getY() + 0.1D, getRandomZ(0.6D), 0, 0.02D, 0);
            }
        }

        @Override
        public boolean doHurtTarget(Entity target) {
            if (!(target instanceof ServerPlayerEntity)) return super.doHurtTarget(target);
            if (Grab.start((ServerPlayerEntity) target)) {
                Grab.smoke((ServerPlayerEntity) target, getX(), getY() + 1, getZ());
                remove();
                return true;
            }
            return false;
        }

        @Override
        protected SoundEvent getAmbientSound() { return SoundEvents.SHEEP_AMBIENT; }

        @Override
        protected float getVoicePitch() { return 0.4F; }
    }

    public static class Ant extends Base {
        public Ant(EntityType<? extends MonsterEntity> t, World w) { super(t, w); }

        @Override
        public float getWalkTargetValue(BlockPos pos, IWorldReader world) { return 0F; }

        @Override
        public boolean doHurtTarget(Entity target) {
            boolean ok = super.doHurtTarget(target);
            if (ok && target instanceof PlayerEntity) {
                ((PlayerEntity) target).addEffect(new EffectInstance(Effects.BLINDNESS, 20));
                playSound(SoundEvents.SILVERFISH_AMBIENT, 1F, 1.8F);
            }
            return ok;
        }

        @Override
        protected SoundEvent getAmbientSound() { return SoundEvents.SILVERFISH_AMBIENT; }

        @Override
        protected SoundEvent getHurtSound(DamageSource s) { return SoundEvents.SILVERFISH_HURT; }

        @Override
        protected SoundEvent getDeathSound() { return SoundEvents.SILVERFISH_DEATH; }

        @Override
        protected void playStepSound(BlockPos pos, BlockState state) { playSound(SoundEvents.SILVERFISH_STEP, 0.4F, 1F); }
    }
}
''')

write(J + 'Grab.java', r'''
package com.classhorror;

import java.util.*;
import net.minecraft.entity.player.ServerPlayerEntity;
import net.minecraft.particles.ParticleTypes;
import net.minecraft.potion.EffectInstance;
import net.minecraft.potion.Effects;
import net.minecraft.util.*;

public class Grab {
    static final Map<UUID, Grab> ACTIVE = new HashMap<>();
    int left = 500, lock = 0, minAway = 0;
    float stamina = 100F;
    boolean held = false;
    double x, y, z;

    public static boolean start(ServerPlayerEntity p) {
        if (ACTIVE.containsKey(p.getUUID()) || p.isCreative() || p.isSpectator()) return false;
        p.stopRiding();
        Grab g = new Grab();
        g.x = p.getX();
        g.y = p.getY();
        g.z = p.getZ();
        ACTIVE.put(p.getUUID(), g);
        p.playNotifySound(SoundEvents.ENDERMAN_SCREAM, SoundCategory.HOSTILE, 2F, 0.5F);
        return true;
    }

    static void smoke(ServerPlayerEntity p, double x, double y, double z) {
        p.getLevel().sendParticles(ParticleTypes.LARGE_SMOKE, x, y, z, 60, 0.4, 0.8, 0.4, 0.02);
    }

    static void look(ServerPlayerEntity p, boolean away) {
        Grab g = ACTIVE.get(p.getUUID());
        if (g == null) return;
        g.held = away;
        if (away) g.minAway = 20;
    }

    static void tick(ServerPlayerEntity p) {
        Grab g = ACTIVE.get(p.getUUID());
        if (g == null) return;
        if (!p.isAlive()) { stop(p); return; }
        g.left--;
        boolean away = (g.held || g.minAway > 0) && g.lock == 0;
        if (g.minAway > 0) g.minAway--;
        if (g.lock > 0) g.lock--;
        if (away) {
            g.stamina -= 1.25F;
            if (g.stamina <= 0F) {
                g.stamina = 0F;
                g.lock = 60;
                g.minAway = 0;
                g.held = false;
            }
        } else {
            g.stamina = Math.min(100F, g.stamina + 1.7F);
            if (g.left % 20 == 0) p.hurt(DamageSource.MAGIC, 1.5F);
        }
        p.addEffect(new EffectInstance(Effects.MOVEMENT_SLOWDOWN, 10, 10, false, false));
        p.setDeltaMovement(0, 0, 0);
        if (p.distanceToSqr(g.x, g.y, g.z) > 0.5) p.connection.teleport(g.x, g.y, g.z, p.yRot, p.xRot);
        if (g.left % 20 == 0) p.playNotifySound(SoundEvents.NOTE_BLOCK_BASEDRUM, SoundCategory.HOSTILE, 2F, 0.5F);
        if (g.left % 80 == 0) p.playNotifySound(SoundEvents.BEACON_AMBIENT, SoundCategory.HOSTILE, 2F, 0.5F);
        if (g.left <= 0) {
            smoke(p, p.getX(), p.getY() + 1, p.getZ());
            stop(p);
        } else if (g.left % 2 == 0) {
            Net.state(p, g.left, g.stamina, g.lock > 0, away);
        }
    }

    static void stop(ServerPlayerEntity p) {
        if (ACTIVE.remove(p.getUUID()) != null) Net.state(p, 0, 100F, false, false);
    }
}
''')

write(J + 'Net.java', r'''
package com.classhorror;

import net.minecraft.entity.player.ServerPlayerEntity;
import net.minecraft.util.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.network.NetworkRegistry;
import net.minecraftforge.fml.network.PacketDistributor;
import net.minecraftforge.fml.network.simple.SimpleChannel;

public class Net {
    public static final SimpleChannel CH = NetworkRegistry.newSimpleChannel(
            new ResourceLocation(ClassHorror.ID, "main"), () -> "1", "1"::equals, "1"::equals);

    public static class Flash { }

    public static class State {
        final int left;
        final float stamina;
        final boolean locked, away;
        State(int left, float stamina, boolean locked, boolean away) {
            this.left = left; this.stamina = stamina; this.locked = locked; this.away = away;
        }
    }

    public static class Look {
        final boolean away;
        public Look(boolean away) { this.away = away; }
    }

    static void init() {
        CH.registerMessage(0, Flash.class, (m, b) -> { }, b -> new Flash(), (m, c) -> {
            c.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> com.classhorror.client.Client.flash()));
            c.get().setPacketHandled(true);
        });
        CH.registerMessage(1, State.class, (m, b) -> {
            b.writeInt(m.left);
            b.writeFloat(m.stamina);
            b.writeBoolean(m.locked);
            b.writeBoolean(m.away);
        }, b -> new State(b.readInt(), b.readFloat(), b.readBoolean(), b.readBoolean()), (m, c) -> {
            c.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                    () -> () -> com.classhorror.client.Client.state(m.left, m.stamina, m.locked, m.away)));
            c.get().setPacketHandled(true);
        });
        CH.registerMessage(2, Look.class, (m, b) -> b.writeBoolean(m.away), b -> new Look(b.readBoolean()), (m, c) -> {
            c.get().enqueueWork(() -> {
                ServerPlayerEntity p = c.get().getSender();
                if (p != null) Grab.look(p, m.away);
            });
            c.get().setPacketHandled(true);
        });
    }

    static void flash(ServerPlayerEntity p) {
        CH.send(PacketDistributor.PLAYER.with(() -> p), new Flash());
    }

    static void state(ServerPlayerEntity p, int left, float stamina, boolean locked, boolean away) {
        CH.send(PacketDistributor.PLAYER.with(() -> p), new State(left, stamina, locked, away));
    }
}
''')

write(J + 'Events.java', r'''
package com.classhorror;

import java.util.Random;
import net.minecraft.entity.*;
import net.minecraft.entity.monster.IMob;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.ServerPlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.CompoundNBT;
import net.minecraft.block.Blocks;
import net.minecraft.potion.*;
import net.minecraft.util.*;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.vector.Vector3d;
import net.minecraft.util.text.TextFormatting;
import net.minecraft.util.text.TranslationTextComponent;
import net.minecraft.world.*;
import net.minecraft.world.biome.Biome;
import net.minecraft.world.biome.MobSpawnInfo;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.*;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.world.BiomeLoadingEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

public class Events {
    @SubscribeEvent
    public static void biome(BiomeLoadingEvent e) {
        if (e.getCategory() == Biome.Category.NETHER || e.getCategory() == Biome.Category.THEEND
                || e.getCategory() == Biome.Category.MUSHROOM) return;
        e.getSpawns().addSpawn(EntityClassification.MONSTER, new MobSpawnInfo.Spawners(ClassHorror.ANT.get(), 30, 3, 4));
        e.getSpawns().addSpawn(EntityClassification.MONSTER, new MobSpawnInfo.Spawners(ClassHorror.ALITA.get(), 15, 1, 1));
        e.getSpawns().addSpawn(EntityClassification.MONSTER, new MobSpawnInfo.Spawners(ClassHorror.RAM.get(), 12, 1, 1));
    }

    private static boolean ground(IServerWorld w, BlockPos pos) {
        return w.getBlockState(pos.below()).isFaceSturdy(w, pos.below(), Direction.UP);
    }

    public static <T extends MobEntity> boolean canSpawnBig(EntityType<T> t, IServerWorld w, SpawnReason r, BlockPos pos, Random rnd) {
        if (r != SpawnReason.NATURAL) return r != SpawnReason.CHUNK_GENERATION;
        long time = w.getLevel().getDayTime();
        if (w.getDifficulty() == Difficulty.PEACEFUL || time < 48000 || !ground(w, pos)) return false;
        boolean night = time % 24000 >= 13000;
        boolean cave = pos.getY() < 50 && !w.canSeeSky(pos);
        if ((!night && !cave) || w.getMaxLocalRawBrightness(pos) > 7 || rnd.nextInt(4) != 0) return false;
        return w.getLevel().getEntitiesOfClass(MobEntity.class, new AxisAlignedBB(pos).inflate(80),
                m -> m.getType() == t).isEmpty();
    }

    public static <T extends MobEntity> boolean canSpawnAnt(EntityType<T> t, IServerWorld w, SpawnReason r, BlockPos pos, Random rnd) {
        if (r != SpawnReason.NATURAL) return r != SpawnReason.CHUNK_GENERATION;
        if (w.getDifficulty() == Difficulty.PEACEFUL || !ground(w, pos) || rnd.nextInt(4) != 0) return false;
        return w.getLevel().getEntitiesOfClass(MobEntity.class, new AxisAlignedBB(pos).inflate(64),
                m -> m.getType() == t).size() < 8;
    }

    private static boolean hasAmulet(PlayerEntity p) {
        return p.inventory.contains(new ItemStack(ClassHorror.AMULET.get()));
    }

    private static void say(PlayerEntity p, String key) {
        p.displayClientMessage(new TranslationTextComponent(key).withStyle(TextFormatting.DARK_RED), false);
    }

    @SubscribeEvent
    public static void spawned(LivingSpawnEvent.SpecialSpawn e) {
        EntityType<?> t = e.getEntity().getType();
        if (e.getSpawnReason() != SpawnReason.NATURAL || (t != ClassHorror.ALITA.get() && t != ClassHorror.RAM.get())) return;
        e.getEntity().level.playSound(null, e.getX(), e.getY(), e.getZ(), SoundEvents.AMBIENT_CAVE, SoundCategory.HOSTILE, 4F, 0.6F);
        for (PlayerEntity p : e.getEntity().level.players()) {
            if (p.distanceToSqr(e.getX(), e.getY(), e.getZ()) < 4096 && hasAmulet(p)) say(p, "msg.classhorror.amulet");
        }
    }

    @SubscribeEvent
    public static void login(PlayerEvent.PlayerLoggedInEvent e) {
        PlayerEntity p = e.getPlayer();
        CompoundNBT saved = p.getPersistentData().getCompound(PlayerEntity.PERSISTED_NBT_TAG);
        if (saved.getBoolean("classhorror_book")) return;
        saved.putBoolean("classhorror_book", true);
        p.getPersistentData().put(PlayerEntity.PERSISTED_NBT_TAG, saved);
        ItemStack book = new ItemStack(ClassHorror.GUIDE.get());
        if (!p.inventory.add(book)) p.drop(book, false);
    }

    @SubscribeEvent
    public static void tick(TickEvent.PlayerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.player instanceof ServerPlayerEntity)) return;
        ServerPlayerEntity p = (ServerPlayerEntity) e.player;
        Grab.tick(p);
        if (p.tickCount % 40 != 0 || !p.isAlive() || p.isSpectator()) return;
        if (p.hasEffect(ClassHorror.TEETH.get())) {
            p.addEffect(new EffectInstance(Effects.CONFUSION, 120, 0, false, false));
            p.addEffect(new EffectInstance(Effects.MOVEMENT_SLOWDOWN, 60, 0, false, false));
        }
        if (hasAmulet(p)) {
            for (MobEntity m : p.level.getEntitiesOfClass(MobEntity.class, p.getBoundingBox().inflate(15), x -> x instanceof IMob)) {
                m.addEffect(new EffectInstance(Effects.GLOWING, 60, 0, false, false));
            }
        }
        atmosphere(p);
    }

    private static void atmosphere(ServerPlayerEntity p) {
        long now = p.level.getGameTime();
        long next = p.getPersistentData().getLong("classhorror_next");
        if (next == 0 || next - now > 6000) {
            p.getPersistentData().putLong("classhorror_next", now + 2400);
            return;
        }
        if (now < next) return;
        boolean dark = p.level.getDayTime() % 24000 >= 13000 || (p.getY() < 50 && !p.level.canSeeSky(p.blockPosition()));
        if (!dark || p.level.getEntitiesOfClass(Mobs.Base.class, p.getBoundingBox().inflate(32)).isEmpty()) return;
        Random r = p.getRandom();
        p.getPersistentData().putLong("classhorror_next", now + 2400 + r.nextInt(2400));
        p.addEffect(new EffectInstance(Effects.BLINDNESS, 60, 0, false, false));
        Vector3d back = p.position().subtract(p.getLookAngle().scale(3));
        SoundEvent[] sounds = {SoundEvents.AMBIENT_CAVE, SoundEvents.WOOD_STEP, SoundEvents.WOODEN_DOOR_OPEN};
        p.level.playSound(null, back.x, back.y, back.z, sounds[r.nextInt(3)], SoundCategory.HOSTILE, 1.5F, 0.5F);
        say(p, "msg.classhorror.scary" + r.nextInt(4));
    }

    @SubscribeEvent
    public static void noEating(LivingEntityUseItemEvent.Start e) {
        if (e.getEntityLiving().hasEffect(ClassHorror.TEETH.get()) && e.getItem().getItem().isEdible()) e.setCanceled(true);
    }

    @SubscribeEvent
    public static void noCake(PlayerInteractEvent.RightClickBlock e) {
        if (e.getPlayer().hasEffect(ClassHorror.TEETH.get())
                && e.getWorld().getBlockState(e.getPos()).getBlock() == Blocks.CAKE) e.setCanceled(true);
    }

    @SubscribeEvent
    public static void cure(LivingEntityUseItemEvent.Finish e) {
        boolean poison = PotionUtils.getMobEffects(e.getItem()).stream().anyMatch(i -> i.getEffect() == Effects.POISON);
        if (!poison || !e.getEntityLiving().hasEffect(ClassHorror.TEETH.get())) return;
        e.getEntityLiving().removeEffect(ClassHorror.TEETH.get());
        e.getEntityLiving().removeEffect(Effects.POISON);
    }

    @SubscribeEvent
    public static void dagger(LivingHurtEvent e) {
        if (!(e.getEntityLiving() instanceof Mobs.Base)) return;
        Entity by = e.getSource().getDirectEntity();
        if (by instanceof PlayerEntity && ((PlayerEntity) by).getMainHandItem().getItem() == ClassHorror.DAGGER.get()) {
            e.setAmount(e.getAmount() * 2F);
        }
    }

    @SubscribeEvent
    public static void death(LivingDeathEvent e) {
        if (e.getEntityLiving() instanceof ServerPlayerEntity) Grab.stop((ServerPlayerEntity) e.getEntityLiving());
    }

    @SubscribeEvent
    public static void logout(PlayerEvent.PlayerLoggedOutEvent e) {
        Grab.ACTIVE.remove(e.getPlayer().getUUID());
    }
}
''')

write(J + 'client/Client.java', r'''
package com.classhorror.client;

import com.classhorror.ClassHorror;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.AbstractGui;
import net.minecraft.util.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderGameOverlayEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.client.registry.RenderingRegistry;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

public class Client {
    static int left, flash;
    static float stamina = 100F;
    static boolean locked, away;

    public static void flash() { flash = 40; }

    public static void openBook() { Minecraft.getInstance().setScreen(new BookScreen()); }

    public static void state(int l, float s, boolean lock, boolean a) {
        left = l; stamina = s; locked = lock; away = a;
    }

    @Mod.EventBusSubscriber(modid = ClassHorror.ID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
    public static class Setup {
        @SubscribeEvent
        public static void setup(FMLClientSetupEvent e) {
            RenderingRegistry.registerEntityRenderingHandler(ClassHorror.ALITA.get(), Renderers.Alita::new);
            RenderingRegistry.registerEntityRenderingHandler(ClassHorror.RAM.get(), Renderers.Ram::new);
            RenderingRegistry.registerEntityRenderingHandler(ClassHorror.ANT.get(), Renderers.Ant::new);
        }
    }

    @Mod.EventBusSubscriber(modid = ClassHorror.ID, value = Dist.CLIENT)
    public static class Game {
        private static final ResourceLocation TEETH = new ResourceLocation(ClassHorror.ID, "textures/gui/teeth.png");

        @SubscribeEvent
        public static void tick(TickEvent.ClientTickEvent e) {
            if (e.phase != TickEvent.Phase.END) return;
            Minecraft mc = Minecraft.getInstance();
            if (flash > 0) flash--;
            if (mc.player == null || !mc.player.isAlive()) {
                left = 0;
                flash = 0;
                return;
            }
            if (left > 0 && !(mc.screen instanceof ScreamerScreen)) mc.setScreen(new ScreamerScreen());
        }

        @SubscribeEvent
        public static void overlay(RenderGameOverlayEvent.Post e) {
            Minecraft mc = Minecraft.getInstance();
            if (e.getType() != RenderGameOverlayEvent.ElementType.ALL || mc.player == null) return;
            boolean cursed = mc.player.hasEffect(ClassHorror.TEETH.get());
            if (flash <= 0 && !cursed) return;
            int w = e.getWindow().getGuiScaledWidth(), h = e.getWindow().getGuiScaledHeight();
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.color4f(1F, 1F, 1F, flash > 0 ? 0.8F : 0.2F);
            mc.getTextureManager().bind(TEETH);
            AbstractGui.blit(e.getMatrixStack(), 0, 0, w, h, 0F, 0F, 256, 256, 256, 256);
            RenderSystem.color4f(1F, 1F, 1F, 1F);
            mc.getTextureManager().bind(AbstractGui.GUI_ICONS_LOCATION);
        }
    }
}
''')

write(J + 'client/BookScreen.java', r'''
package com.classhorror.client;

import com.mojang.blaze3d.matrix.MatrixStack;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.button.Button;
import net.minecraft.util.IReorderingProcessor;
import net.minecraft.util.text.StringTextComponent;
import net.minecraft.util.text.TranslationTextComponent;

public class BookScreen extends Screen {
    private static final int PAGES = 10;
    private int page = 0;

    public BookScreen() { super(new StringTextComponent("")); }

    @Override
    protected void init() {
        addButton(new Button(width / 2 - 105, height - 26, 100, 20,
                new TranslationTextComponent("gui.classhorror.back"), b -> page = Math.max(0, page - 1)));
        addButton(new Button(width / 2 + 5, height - 26, 100, 20,
                new TranslationTextComponent("gui.classhorror.next"), b -> page = Math.min(PAGES - 1, page + 1)));
    }

    @Override
    public boolean isPauseScreen() { return false; }

    @Override
    public void render(MatrixStack ms, int mouseX, int mouseY, float partial) {
        renderBackground(ms);
        int w = Math.min(width - 16, 280);
        int x = (width - w) / 2;
        fill(ms, x - 2, 6, x + w + 2, height - 30, 0xFF5A0000);
        fill(ms, x, 8, x + w, height - 32, 0xFF140C0C);
        int y = 14;
        for (IReorderingProcessor line : font.split(new TranslationTextComponent("book.classhorror." + page), w - 16)) {
            font.draw(ms, line, x + 8, y, 0xE8D8C0);
            y += 10;
        }
        drawCenteredString(ms, font, (page + 1) + " / " + PAGES, width / 2, height - 43, 0x887766);
        super.render(ms, mouseX, mouseY, partial);
    }
}
''')

write(J + 'client/ScreamerScreen.java', r'''
package com.classhorror.client;

import com.classhorror.ClassHorror;
import com.classhorror.Net;
import com.mojang.blaze3d.matrix.MatrixStack;
import com.mojang.blaze3d.systems.RenderSystem;
import java.util.Random;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.resources.I18n;
import net.minecraft.util.ResourceLocation;
import net.minecraft.util.text.StringTextComponent;

public class ScreamerScreen extends Screen {
    private static final ResourceLocation PHOTO = new ResourceLocation(ClassHorror.ID, "textures/gui/screamer_photo.png");
    private final Random random = new Random();
    private float shift = 0F;

    public ScreamerScreen() { super(new StringTextComponent("")); }

    @Override
    public boolean isPauseScreen() { return false; }

    @Override
    public boolean shouldCloseOnEsc() { return false; }

    @Override
    public void tick() {
        if (Client.left <= 0) {
            minecraft.setScreen(null);
            return;
        }
        float goal = Client.away ? width * 1.2F : 0F;
        shift += (goal - shift) * 0.4F;
    }

    private boolean over(double x, double y) {
        return Math.abs(x - width / 2.0) <= 80 && Math.abs(y - (height - 50)) <= 16;
    }

    @Override
    public boolean mouseClicked(double x, double y, int button) {
        if (over(x, y) && !Client.locked) Net.CH.sendToServer(new Net.Look(true));
        return true;
    }

    @Override
    public boolean mouseReleased(double x, double y, int button) {
        Net.CH.sendToServer(new Net.Look(false));
        return true;
    }

    @Override
    public void render(MatrixStack ms, int mouseX, int mouseY, float partial) {
        fill(ms, 0, 0, width, height, 0xFF000000);
        int size = (int) (Math.max(width, height) * (1F + (500 - Client.left) / 2000F));
        int jx = random.nextInt(5) - 2, jy = random.nextInt(5) - 2;
        RenderSystem.color4f(1F, 1F, 1F, 1F);
        minecraft.getTextureManager().bind(PHOTO);
        blit(ms, (width - size) / 2 + (int) shift + jx, (height - size) / 2 + jy, size, size, 0F, 0F, 512, 512, 512, 512);

        int cx = width / 2, cy = height - 50;
        fill(ms, cx - 81, cy - 17, cx + 81, cy + 17, 0xFFFFFFFF);
        fill(ms, cx - 80, cy - 16, cx + 80, cy + 16, Client.locked ? 0xFFDD0000 : 0xFF202020);
        drawCenteredString(ms, font, I18n.get(Client.locked ? "gui.classhorror.tired" : "gui.classhorror.look_away"), cx, cy - 4, 0xFFFFFF);
        fill(ms, cx - 81, cy + 22, cx + 81, cy + 30, 0xFF333333);
        fill(ms, cx - 80, cy + 23, cx - 80 + (int) (160 * Client.stamina / 100F), cy + 29, 0xFF30D060);
        drawCenteredString(ms, font, String.valueOf((Client.left + 19) / 20), cx, 10, 0xFFFFFF);
    }
}
''')

write(J + 'client/AlitaModel.java', r'''
package com.classhorror.client;

import com.classhorror.Mobs;
import com.mojang.blaze3d.matrix.MatrixStack;
import com.mojang.blaze3d.vertex.IVertexBuilder;
import net.minecraft.client.renderer.entity.model.EntityModel;
import net.minecraft.client.renderer.model.ModelRenderer;

public class AlitaModel extends EntityModel<Mobs.Alita> {
    private final ModelRenderer waist, head, jaw, rightArm, leftArm, rightLeg, leftLeg;

    public AlitaModel() {
        texWidth = 64;
        texHeight = 64;
        waist = new ModelRenderer(this);
        waist.setPos(0F, 6F, 0F);
        ModelRenderer body = new ModelRenderer(this);
        body.texOffs(0, 16).addBox(-3F, -16F, -1.5F, 6F, 16F, 3F);
        waist.addChild(body);
        head = new ModelRenderer(this);
        head.setPos(0F, -16F, 0F);
        head.texOffs(0, 0).addBox(-4F, -8F, -4F, 8F, 8F, 8F);
        waist.addChild(head);
        jaw = new ModelRenderer(this);
        jaw.texOffs(32, 0).addBox(-4F, 0F, -4F, 8F, 3F, 8F);
        head.addChild(jaw);
        rightArm = new ModelRenderer(this);
        rightArm.setPos(-4F, -15F, 0F);
        rightArm.texOffs(24, 16).addBox(-1F, 0F, -1F, 2F, 30F, 2F);
        rightArm.texOffs(44, 16).addBox(-2.5F, 26F, -2.5F, 5F, 7F, 5F);
        waist.addChild(rightArm);
        leftArm = new ModelRenderer(this);
        leftArm.setPos(4F, -15F, 0F);
        leftArm.texOffs(24, 16).addBox(-1F, 0F, -1F, 2F, 30F, 2F);
        waist.addChild(leftArm);
        rightLeg = leg(-2F);
        leftLeg = leg(2F);
    }

    private ModelRenderer leg(float x) {
        ModelRenderer leg = new ModelRenderer(this);
        leg.setPos(x, 6F, 0F);
        leg.texOffs(32, 16).addBox(-1.5F, 0F, -1.5F, 3F, 18F, 3F);
        return leg;
    }

    @Override
    public void setupAnim(Mobs.Alita e, float swing, float amount, float age, float yaw, float pitch) {
        float hit = (float) Math.sin(attackTime * Math.PI);
        head.yRot = yaw * 0.01745F;
        head.xRot = pitch * 0.01745F;
        head.zRot = (int) age % 50 < 6 ? 0.52F + (float) Math.sin(age * 3F) * 0.08F : (float) Math.sin(age * 0.1F) * 0.08F;
        waist.zRot = (float) Math.sin(swing * 0.7F) * 0.3F * amount + ((int) (age / 3F) % 7 == 0 ? 0.08F * amount : 0F);
        waist.xRot = 0.15F * amount + hit * 0.3F;
        jaw.xRot = 0.35F + (float) Math.sin(age * 0.3F) * 0.1F + hit * 0.6F;
        rightLeg.xRot = (float) Math.cos(swing * 0.66F) * 1.2F * amount;
        leftLeg.xRot = -rightLeg.xRot;
        rightArm.xRot = -waist.xRot - rightLeg.xRot * 0.3F - hit * 2F;
        leftArm.xRot = -waist.xRot - leftLeg.xRot * 0.3F - hit * 2F;
        rightArm.zRot = 0.06F;
        leftArm.zRot = -0.06F;
    }

    @Override
    public void renderToBuffer(MatrixStack ms, IVertexBuilder b, int light, int overlay, float r, float g, float bl, float a) {
        waist.render(ms, b, light, overlay, r, g, bl, a);
        rightLeg.render(ms, b, light, overlay, r, g, bl, a);
        leftLeg.render(ms, b, light, overlay, r, g, bl, a);
    }
}
''')

write(J + 'client/RamModel.java', r'''
package com.classhorror.client;

import com.classhorror.Mobs;
import com.mojang.blaze3d.matrix.MatrixStack;
import com.mojang.blaze3d.vertex.IVertexBuilder;
import net.minecraft.client.renderer.entity.model.EntityModel;
import net.minecraft.client.renderer.model.ModelRenderer;

public class RamModel extends EntityModel<Mobs.Ram> {
    private final ModelRenderer waist, head, rightArm, leftArm, rightLeg, leftLeg;

    public RamModel() {
        texWidth = 64;
        texHeight = 64;
        waist = new ModelRenderer(this);
        waist.setPos(0F, 10F, 0F);
        ModelRenderer body = new ModelRenderer(this);
        body.texOffs(0, 16).addBox(-5F, -14F, -3F, 10F, 14F, 6F);
        waist.addChild(body);
        head = new ModelRenderer(this);
        head.setPos(0F, -14F, -1F);
        head.texOffs(0, 0).addBox(-4F, -8F, -4F, 8F, 8F, 8F);
        head.texOffs(32, 0).addBox(-3F, -4F, -8F, 6F, 4F, 4F);
        for (int s = -1; s <= 1; s += 2) {
            head.texOffs(0, 48).addBox(s < 0 ? -8F : 4F, -9F, -2F, 4F, 3F, 3F);
            head.texOffs(16, 48).addBox(s < 0 ? -9F : 7F, -8F, -1F, 2F, 7F, 2F);
            head.texOffs(26, 48).addBox(s < 0 ? -9F : 7F, -3F, -5F, 2F, 2F, 4F);
        }
        waist.addChild(head);
        rightArm = arm(-6.5F);
        leftArm = arm(6.5F);
        rightLeg = leg(-2.5F);
        leftLeg = leg(2.5F);
    }

    private ModelRenderer arm(float x) {
        ModelRenderer arm = new ModelRenderer(this);
        arm.setPos(x, -13F, 0F);
        arm.texOffs(32, 16).addBox(-1.5F, 0F, -1.5F, 3F, 16F, 3F);
        waist.addChild(arm);
        return arm;
    }

    private ModelRenderer leg(float x) {
        ModelRenderer leg = new ModelRenderer(this);
        leg.setPos(x, 10F, 0F);
        leg.texOffs(44, 16).addBox(-2F, 0F, -2F, 4F, 14F, 4F);
        leg.texOffs(40, 48).addBox(-2.5F, 11F, -3F, 5F, 3F, 5F);
        return leg;
    }

    @Override
    public void setupAnim(Mobs.Ram e, float swing, float amount, float age, float yaw, float pitch) {
        float hit = (float) Math.sin(attackTime * Math.PI);
        waist.zRot = (float) Math.sin(swing * 0.5F) * 0.18F * amount;
        waist.xRot = 0.1F + 0.3F * amount;
        head.yRot = yaw * 0.01745F;
        head.xRot = pitch * 0.01745F + 0.2F + 0.25F * amount + hit * 0.8F;
        rightLeg.xRot = (float) Math.cos(swing * 0.8F) * 1.4F * amount;
        leftLeg.xRot = -rightLeg.xRot;
        rightArm.xRot = leftLeg.xRot * 0.6F - hit * 1.5F;
        leftArm.xRot = rightLeg.xRot * 0.6F - hit * 1.5F;
        rightArm.zRot = 0.1F + (float) Math.sin(age * 0.08F) * 0.05F;
        leftArm.zRot = -rightArm.zRot;
    }

    @Override
    public void renderToBuffer(MatrixStack ms, IVertexBuilder b, int light, int overlay, float r, float g, float bl, float a) {
        waist.render(ms, b, light, overlay, r, g, bl, a);
        rightLeg.render(ms, b, light, overlay, r, g, bl, a);
        leftLeg.render(ms, b, light, overlay, r, g, bl, a);
    }
}
''')

write(J + 'client/AntModel.java', r'''
package com.classhorror.client;

import com.classhorror.Mobs;
import com.mojang.blaze3d.matrix.MatrixStack;
import com.mojang.blaze3d.vertex.IVertexBuilder;
import net.minecraft.client.renderer.entity.model.EntityModel;
import net.minecraft.client.renderer.model.ModelRenderer;

public class AntModel extends EntityModel<Mobs.Ant> {
    private final ModelRenderer body, head, jawRight, jawLeft;
    private final ModelRenderer[] legs = new ModelRenderer[6];

    public AntModel() {
        texWidth = 64;
        texHeight = 32;
        body = new ModelRenderer(this);
        body.setPos(0F, 21F, 0F);
        body.texOffs(24, 0).addBox(-2F, -1.5F, -2F, 4F, 3F, 4F);
        body.texOffs(0, 0).addBox(-3F, -2F, 2F, 6F, 4F, 6F);
        head = new ModelRenderer(this);
        head.setPos(0F, 21F, -2F);
        head.texOffs(40, 0).addBox(-2F, -2F, -4F, 4F, 4F, 4F);
        jawRight = mandible(-1.5F);
        jawLeft = mandible(1.5F);
        for (int i = 0; i < 6; i++) {
            boolean right = i < 3;
            legs[i] = new ModelRenderer(this);
            legs[i].setPos(right ? -2F : 2F, 21F, -1.5F + (i % 3) * 1.5F);
            legs[i].texOffs(10, 12).addBox(right ? -6F : 0F, -0.5F, -0.5F, 6F, 1F, 1F);
        }
    }

    private ModelRenderer mandible(float x) {
        ModelRenderer m = new ModelRenderer(this);
        m.setPos(x, 1F, -4F);
        m.texOffs(0, 12).addBox(-0.5F, -0.5F, -3F, 1F, 1F, 3F);
        head.addChild(m);
        return m;
    }

    @Override
    public void setupAnim(Mobs.Ant e, float swing, float amount, float age, float yaw, float pitch) {
        head.yRot = yaw * 0.01745F;
        jawRight.yRot = -0.2F - (float) Math.sin(age * 0.8F) * 0.25F;
        jawLeft.yRot = -jawRight.yRot;
        for (int i = 0; i < 6; i++) {
            legs[i].zRot = i < 3 ? -0.5F : 0.5F;
            legs[i].yRot = (i % 3 - 1) * (i < 3 ? 0.4F : -0.4F) + (float) Math.cos(swing * 2F + i * 2.1F) * 0.8F * amount;
        }
    }

    @Override
    public void renderToBuffer(MatrixStack ms, IVertexBuilder b, int light, int overlay, float r, float g, float bl, float a) {
        body.render(ms, b, light, overlay, r, g, bl, a);
        head.render(ms, b, light, overlay, r, g, bl, a);
        for (ModelRenderer leg : legs) leg.render(ms, b, light, overlay, r, g, bl, a);
    }
}
''')

write(J + 'client/Eyes.java', r'''
package com.classhorror.client;

import com.classhorror.ClassHorror;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.IEntityRenderer;
import net.minecraft.client.renderer.entity.layers.AbstractEyesLayer;
import net.minecraft.client.renderer.entity.model.EntityModel;
import net.minecraft.entity.Entity;
import net.minecraft.util.ResourceLocation;

public class Eyes<T extends Entity, M extends EntityModel<T>> extends AbstractEyesLayer<T, M> {
    private final RenderType type;

    public Eyes(IEntityRenderer<T, M> r, String name) {
        super(r);
        type = RenderType.eyes(new ResourceLocation(ClassHorror.ID, "textures/entity/" + name + ".png"));
    }

    @Override
    public RenderType renderType() { return type; }
}
''')

write(J + 'client/Renderers.java', r'''
package com.classhorror.client;

import com.classhorror.ClassHorror;
import com.classhorror.Mobs;
import net.minecraft.client.renderer.entity.EntityRendererManager;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.util.ResourceLocation;

public class Renderers {
    private static ResourceLocation tex(String n) {
        return new ResourceLocation(ClassHorror.ID, "textures/entity/" + n + ".png");
    }

    public static class Alita extends MobRenderer<Mobs.Alita, AlitaModel> {
        public Alita(EntityRendererManager m) {
            super(m, new AlitaModel(), 0.5F);
            addLayer(new Eyes<>(this, "alita_eyes"));
        }

        @Override
        public ResourceLocation getTextureLocation(Mobs.Alita e) { return tex("alita"); }
    }

    public static class Ram extends MobRenderer<Mobs.Ram, RamModel> {
        public Ram(EntityRendererManager m) {
            super(m, new RamModel(), 0.6F);
            addLayer(new Eyes<>(this, "ram_eyes"));
        }

        @Override
        public ResourceLocation getTextureLocation(Mobs.Ram e) { return tex("ram"); }
    }

    public static class Ant extends MobRenderer<Mobs.Ant, AntModel> {
        public Ant(EntityRendererManager m) { super(m, new AntModel(), 0.25F); }

        @Override
        public ResourceLocation getTextureLocation(Mobs.Ant e) { return tex("ant"); }
    }
}
''')

def png(path, w, h, pixel):
    raw = b''.join(b'\x00' + b''.join(bytes(pixel(x, y)) for x in range(w)) for y in range(h))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

def noise(x, y):
    return (x * 37 + y * 91 + x * y * 7) % 13

NONE = (0, 0, 0, 0)
T = A + 'textures/'

def alita(x, y):
    n = noise(x, y)
    if 8 <= x < 16 and 8 <= y < 16:
        if y == 10 and x in (9, 10, 13, 14): return (255, 255, 255, 255)
        if y in (9, 11) and x in (9, 10, 13, 14): return (30, 10, 10, 255)
        if y >= 13: return (240, 235, 205, 255) if y == 13 and x % 2 == 0 else (60, 0, 5, 255)
    if 40 <= x < 48 and y < 8: return (90 + n * 3, 5, 10, 255)
    if 40 <= x < 48 and 8 <= y < 11:
        return (240, 235, 205, 255) if y == 8 and x % 2 else (80, 10, 15, 255)
    if y < 8 and x < 32: return (18 + n, 10, 14, 255)
    if x >= 44 and 16 <= y < 28:
        if y < 22 and x < 59: return (130, 85, 45, 255)
        return (240, 235, 200, 255) if n < 7 else (140, 200, 210, 255)
    if x < 18 and 16 <= y < 36:
        return (120, 10, 20, 255) if n == 0 else (40 + n, 18, 30, 255)
    return (165 + n * 2, 160 + n * 2, 155 + n, 255)

def ram(x, y):
    n = noise(x, y)
    if 8 <= x < 16 and 8 <= y < 16 and y == 11 and x in (9, 10, 13, 14): return (255, 20, 0, 255)
    if y >= 48 and x < 38:
        s = (y % 3) * 25
        return (190 - s, 170 - s, 130 - s, 255)
    if y >= 48: return (12 + n, 10, 10, 255)
    return (30 + n * 2, 22 + n, 22 + n, 255)

png(T + 'entity/alita.png', 64, 64, alita)
png(T + 'entity/ram.png', 64, 64, ram)
png(T + 'entity/alita_eyes.png', 64, 64, lambda x, y: (255, 255, 255, 255) if y == 10 and x in (9, 10, 13, 14) else NONE)
png(T + 'entity/ram_eyes.png', 64, 64, lambda x, y: (255, 0, 0, 255) if y == 11 and x in (9, 10, 13, 14) else NONE)
png(T + 'entity/ant.png', 64, 32,
    lambda x, y: (170, 20, 15, 255) if y % 5 == 0 or noise(x, y) == 0 else (18 + noise(x, y), 10, 10, 255))

def teeth(x, y):
    tri = abs((x % 32) - 16)
    top = 92 - tri * 4
    low = 256 - top
    if y < 22 or y > 234: return (110, 0, 10, 255)
    if y < top or y > low:
        return (120, 100, 60, 255) if tri > 13 else (240, 232, 195, 235)
    return NONE

png(T + 'gui/teeth.png', 256, 256, teeth)

def sprite(name, rows, colors):
    png(T + 'item/%s.png' % name, 16, 16,
        lambda x, y: colors.get(rows[y // 2][x // 2], NONE))

W, K, Rd, G, Br, C, Gr = ((240, 235, 205, 255), (25, 15, 15, 255), (180, 25, 25, 255), (235, 190, 50, 255),
                          (120, 75, 40, 255), (140, 200, 210, 255), (80, 200, 90, 255))
sprite('teeth_jar', ['..bbbb..', '..bbbb..', '.cccccc.', '.c....c.', '.cw.w.c.', '.cwwwwc.', '.cwwwwc.', '..cccc..'],
       {'b': Br, 'c': C, 'w': W})
sprite('horror_guide', ['.kkkkkk.', '.krrrrkw', '.krwwrkw', '.krrrrkw', '.krwwrkw', '.krrrrkw', '.kkkkkkw', '..wwwwww'],
       {'k': K, 'r': Rd, 'w': W})
sprite('silence_amulet', ['.g....g.', '..g..g..', '...gg...', '..gggg..', '.ggkkgg.', '.gkrrkg.', '.ggkkgg.', '..gggg..'],
       {'g': G, 'k': K, 'r': Rd})
sprite('spare_tooth', ['........', '.wwwwww.', '.wwwwww.', '.wwwwww.', '..wwww..', '..w..w..', '..w..w..', '........'], {'w': W})
sprite('aslan_chitin', ['........', '...kk...', '..krrk..', '.krkkrk.', '.kkrrkk.', '..kkkk..', '...kk...', '........'],
       {'k': K, 'r': Rd})
sprite('hunter_dagger', ['.......w', '......ww', '.....ww.', '....ww..', '.g.ww...', '..gw....', '..bg....', '.b..g...'],
       {'w': W, 'g': G, 'b': Br})
sprite('antidote', ['...bb...', '...cc...', '...cc...', '..c..c..', '.cggggc.', '.cggggc.', '.cggggc.', '..cccc..'],
       {'b': Br, 'c': C, 'g': Gr})

def egg(base, spot):
    def p(x, y):
        dx, dy = (x - 7.5) / (5.2 if y > 7 else 4.4), (y - 8) / 7.0
        if dx * dx + dy * dy > 1: return NONE
        return spot + (255,) if noise(x, y) < 3 else base + (255,)
    return p

for name, base, spot in (('alita_spawn_egg', (60, 20, 40), (240, 235, 200)),
                         ('suleyman_spawn_egg', (40, 30, 28), (255, 40, 0)),
                         ('aslan_spawn_egg', (25, 15, 15), (200, 30, 20))):
    png(T + 'item/%s.png' % name, 16, 16, egg(base, spot))

png(T + 'mob_effect/spare_teeth.png', 18, 18,
    lambda x, y: W if (3 <= y < 9 - abs(x % 6 - 3) * 2) or (15 > y > 8 + abs(x % 6 - 3) * 2) else NONE)

for n in ('teeth_jar', 'horror_guide', 'silence_amulet', 'spare_tooth', 'aslan_chitin', 'hunter_dagger', 'antidote',
          'alita_spawn_egg', 'suleyman_spawn_egg', 'aslan_spawn_egg'):
    parent = "item/handheld" if n == 'hunter_dagger' else "item/generated"
    js(A + 'models/item/%s.json' % n, {"parent": parent, "textures": {"layer0": "classhorror:item/" + n}})

photo = T + 'gui/screamer_photo.png'
png(photo, 512, 512, lambda x, y: (255, 0, 0, 255)
    if ((x - 170) ** 2 + (y - 200) ** 2 < 1600 or (x - 342) ** 2 + (y - 200) ** 2 < 1600
        or (330 < y < 400 and 130 < x < 382 and (x // 21) % 2)) else (10, 0, 0, 255))
found = sorted(glob.glob('photo.*') + glob.glob('screamer_photo.*') + glob.glob('Screenshot*.*'))
if found:
    try:
        from PIL import Image, ImageOps
        img = ImageOps.exif_transpose(Image.open(found[0])).convert('RGBA')
        ImageOps.fit(img, (512, 512), centering=(0.5, 0.35)).save(photo)
    except ImportError:
        if found[0].endswith('.png'):
            shutil.copy(found[0], photo)

def item(n):
    return {"item": n if ':' in n else 'minecraft:' + n}

def shapeless(name, parts, result):
    js(D + 'recipes/%s.json' % name, {"type": "minecraft:crafting_shapeless",
        "ingredients": [item(p) for p in parts], "result": result})

def shaped(name, pattern, key):
    js(D + 'recipes/%s.json' % name, {"type": "minecraft:crafting_shaped", "pattern": pattern,
        "key": {k: item(v) for k, v in key.items()}, "result": {"item": "classhorror:" + name}})

shapeless('horror_guide', ['book', 'rotten_flesh'], {"item": "classhorror:horror_guide"})
shapeless('antidote', ['glass_bottle', 'classhorror:aslan_chitin', 'sugar'], {"item": "classhorror:antidote"})
shapeless('poison_potion', ['glass_bottle', 'spider_eye', 'brown_mushroom'],
          {"item": "minecraft:potion", "nbt": "{Potion:\"minecraft:poison\"}"})
shaped('silence_amulet', [' G ', 'GEG', ' C '], {'G': 'gold_ingot', 'E': 'ender_pearl', 'C': 'classhorror:aslan_chitin'})
shaped('hunter_dagger', ['T', 'I', 'S'], {'T': 'classhorror:spare_tooth', 'I': 'iron_ingot', 'S': 'stick'})

def loot(entity, drop, chance):
    pool = {"rolls": 1, "entries": [{"type": "minecraft:item", "name": "classhorror:" + drop}]}
    if chance < 1:
        pool["conditions"] = [{"condition": "minecraft:random_chance", "chance": chance}]
    js(D + 'loot_tables/entities/%s.json' % entity, {"type": "minecraft:entity", "pools": [pool]})

loot('aslan_ant', 'aslan_chitin', 1)
loot('alita_monster', 'spare_tooth', 0.35)

lang = {
    "itemGroup.classhorror": "Class Horror",
    "entity.classhorror.alita_monster": "Алита",
    "entity.classhorror.suleyman_ram": "Баран Сулейман",
    "entity.classhorror.aslan_ant": "Муравей Аслан",
    "item.classhorror.alita_spawn_egg": "Яйцо призыва: Алита",
    "item.classhorror.suleyman_spawn_egg": "Яйцо призыва: Баран Сулейман",
    "item.classhorror.aslan_spawn_egg": "Яйцо призыва: Муравей Аслан",
    "item.classhorror.teeth_jar": "Банка запасных зубов",
    "item.classhorror.horror_guide": "Дневник класса: Правила выживания",
    "item.classhorror.silence_amulet": "Амулет Тишины",
    "item.classhorror.spare_tooth": "Запасной зуб",
    "item.classhorror.aslan_chitin": "Хитин Аслана",
    "item.classhorror.hunter_dagger": "Кинжал Охотника",
    "item.classhorror.antidote": "Антидот из банки",
    "effect.classhorror.spare_teeth": "Запасные зубы",
    "gui.classhorror.look_away": "ОТВЕРНУТЬСЯ",
    "gui.classhorror.tired": "Нет сил...",
    "gui.classhorror.back": "Назад",
    "gui.classhorror.next": "Вперёд",
    "msg.classhorror.amulet": "Амулет шепчет: рядом кто-то появился...",
    "msg.classhorror.scary0": "Кто-то смотрит тебе в затылок...",
    "msg.classhorror.scary1": "Ты слышишь стук зубов в темноте...",
    "msg.classhorror.scary2": "За спиной скрипнула половица...",
    "msg.classhorror.scary3": "Не оборачивайся.",
    "book.classhorror.0": "ДНЕВНИК КЛАССА\n\nЕсли ты это читаешь, уроки уже не кончатся. Что-то поселилось в темноте.\n\nПервые два дня выползают только муравьи. С третьего дня ночью и в пещерах приходят остальные.\n\nНе стой в темноте. Ставь факелы.",
    "book.classhorror.1": "АЛИТА\n\nВысокая, худая, с огромной пастью и банкой зубов. Голова дёргается, руки почти до земли.\n\nЕё укус вешает проклятие «Запасные зубы»: здоровье уходит, тошнит, есть нельзя. Молоко не поможет.",
    "book.classhorror.2": "СПАСЕНИЕ ОТ ЗУБОВ\n\nВыпей зелье отравления или антидот из банки.\n\nЗелье (в любых клетках):\nпузырёк + паучий глаз + коричневый гриб\n\nДержи лекарство на хотбаре!",
    "book.classhorror.3": "БАРАН СУЛЕЙМАН\n\nРога, красные глаза, дым под копытами. Если подойдёт вплотную, ты застынешь на 25 секунд и увидишь ЕГО фото.\n\nПока смотришь, теряешь здоровье.",
    "book.classhorror.4": "КАК ВЫЖИТЬ\n\nУдерживай кнопку ОТВЕРНУТЬСЯ. Сил хватает на 4 секунды.\n\nЕсли полоска кончится, кнопка покраснеет на 3 секунды.\n\nСовет: отпускай кнопку чуть раньше и не давай полоске упасть до нуля. Подходи с полным здоровьем.",
    "book.classhorror.5": "МУРАВЕЙ АСЛАН\n\nЧёрно-красные, ходят стайками. Кусают слабо, но на секунду ослепляют. Слепота перед Алитой стоит жизни.\n\nИз них падает Хитин Аслана: он нужен для амулета и антидота.",
    "book.classhorror.6": "КРАФТ: КНИГА\nлюбые клетки: книга + гнилая плоть\n\nКРАФТ: АНТИДОТ\nлюбые клетки: пузырёк + хитин + сахар",
    "book.classhorror.7": "АМУЛЕТ ТИШИНЫ\n[ . ][ З ][ . ]\n[ З ][ Ж ][ З ]\n[ . ][ Х ][ . ]\nЗ - золотой слиток\nЖ - жемчуг Края\nХ - хитин\n\nВ инвентаре подсвечивает монстров в 15 блоках.",
    "book.classhorror.8": "КИНЖАЛ ОХОТНИКА\n[ . ][ Т ][ . ]\n[ . ][ И ][ . ]\n[ . ][ П ][ . ]\nТ - запасной зуб\nИ - железный слиток\nП - палка\n\nПо монстрам дневника урон вдвое.",
    "book.classhorror.9": "ПОСЛЕДНЯЯ СТРАНИЦА\n\nЗапасной зуб иногда выпадает из Алиты.\n\nЕсли слышишь шаги за спиной и свет моргнул, значит, кто-то рядом.\n\nУдачи."
}
js(A + 'lang/ru_ru.json', lang)
js(A + 'lang/en_us.json', lang)
print('OK Class Horror 1.0.0')
