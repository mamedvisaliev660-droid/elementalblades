import os, re, sys, json, zlib, struct, subprocess

if not os.path.exists('build.gradle'):
    sys.exit('build.gradle not found')
BASE = 'src/main/java/com/elementalblades/'
RES = 'src/main/resources/'
if not os.path.exists(BASE + 'entity/CharacterEntity.java'):
    subprocess.check_call([sys.executable, 'update_v3.py'])

def write(path, text):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

def java(name, src):
    write(BASE + name, ''.join(c if ord(c) < 128 else '\\u%04x' % ord(c) for c in src))

def js(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, indent=2))

java('v4/Ids.java', r'''
package com.elementalblades.v4;

import java.util.*;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.monster.IMob;
import net.minecraft.util.ResourceLocation;

public final class Ids {
    public static final String MOD = "elementalblades";
    public static final List<String> SLAYERS = Arrays.asList("tanjiro","nezuko","zenitsu","inosuke","rengoku","giyu","mitsuri","shinobu");
    public static final List<String> DEMONS = Arrays.asList("muzan","akaza","douma","kokushibo","rui","nakime");

    public static String path(Entity e) {
        ResourceLocation id = e.getType().getRegistryName();
        return id != null && id.getNamespace().equals(MOD) ? id.getPath() : "";
    }
    public static boolean slayer(Entity e) { return SLAYERS.contains(path(e)); }
    public static boolean demon(Entity e) { return DEMONS.contains(path(e)); }
    public static boolean enemy(LivingEntity e) { return demon(e) || (e instanceof IMob && !slayer(e)); }
}
''')

java('v4/Net.java', r'''
package com.elementalblades.v4;

import net.minecraft.entity.player.ServerPlayerEntity;
import net.minecraft.util.ResourceLocation;
import net.minecraftforge.fml.network.NetworkRegistry;
import net.minecraftforge.fml.network.PacketDistributor;
import net.minecraftforge.fml.network.simple.SimpleChannel;

public final class Net {
    public static float clientBreath = 100F;
    public static final SimpleChannel CH = NetworkRegistry.newSimpleChannel(
            new ResourceLocation(Ids.MOD, "v4"), () -> "4", "4"::equals, "4"::equals);

    public static class Breath {
        final float v;
        public Breath(float v) { this.v = v; }
    }
    public static class Switch { }

    public static void init() {
        CH.registerMessage(0, Breath.class, (m, b) -> b.writeFloat(m.v), b -> new Breath(b.readFloat()), (m, c) -> {
            c.get().enqueueWork(() -> clientBreath = m.v);
            c.get().setPacketHandled(true);
        });
        CH.registerMessage(1, Switch.class, (m, b) -> { }, b -> new Switch(), (m, c) -> {
            c.get().enqueueWork(() -> {
                ServerPlayerEntity p = c.get().getSender();
                if (p != null) Kata.next(p);
            });
            c.get().setPacketHandled(true);
        });
    }

    public static void sendBreath(ServerPlayerEntity p, float v) {
        CH.send(PacketDistributor.PLAYER.with(() -> p), new Breath(v));
    }
}
''')

java('v4/Kata.java', r'''
package com.elementalblades.v4;

import java.util.*;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.passive.TameableEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.ServerPlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.particles.*;
import net.minecraft.potion.*;
import net.minecraft.util.*;
import net.minecraft.util.math.vector.Vector3d;
import net.minecraft.util.text.StringTextComponent;
import net.minecraft.util.text.TextFormatting;
import net.minecraft.world.server.ServerWorld;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Ids.MOD)
public final class Kata {
    private static final Map<String, String[]> NAMES = new HashMap<>();
    static {
        NAMES.put("water_katana", new String[]{"Первый стиль: Рассекающая водная гладь","Второй стиль: Водяное колесо","Десятый стиль: Дракон перемен"});
        NAMES.put("flame_katana", new String[]{"Первый стиль: Неведомый огонь","Четвёртый стиль: Цветущее пламя","Пятый стиль: Пламенный тигр"});
        NAMES.put("tanjiro_katana", new String[]{"Танец огненного бога: Вальс","Танец огненного бога: Палящее колесо","Танец огненного бога: Солнечный дракон"});
        NAMES.put("love_katana", new String[]{"Первый стиль: Трепет первой любви","Третий стиль: Кошачий ливень","Пятый стиль: Дикие когти любви"});
        NAMES.put("zenitsu_blade", new String[]{"Первый стиль: Вспышка грома","Шестикратная вспышка","Седьмой стиль: Бог огненного грома"});
        NAMES.put("inosuke_blade", new String[]{"Первый клык: Пронзание","Пятый клык: Бешеная резня","Второй клык: Разрез"});
        NAMES.put("shinobu_blade", new String[]{"Танец жала: Трепет","Танец бабочки: Каприз","Танец стрекозы: Шестиугольник"});
        NAMES.put("kokushibo_blade", new String[]{"Первая форма: Тёмная луна","Вторая форма: Луна в жемчугах","Пятая форма: Лунный дух бедствий"});
    }
    private static final float[] COST = {20F, 30F, 35F};

    private interface Task { boolean tick(); }
    private static final List<Task> TASKS = new ArrayList<>();

    private static String blade(ItemStack s) {
        ResourceLocation id = s.getItem().getRegistryName();
        if (id == null || !id.getNamespace().equals(Ids.MOD) || !NAMES.containsKey(id.getPath())) return null;
        return id.getPath();
    }

    private static int style(ItemStack s) {
        return s.hasTag() ? Math.floorMod(s.getTag().getInt("eb_style"), 3) : 0;
    }

    private static void say(PlayerEntity p, String text) {
        p.displayClientMessage(new StringTextComponent(text).withStyle(TextFormatting.AQUA), true);
    }

    public static void next(PlayerEntity p) {
        ItemStack s = p.getMainHandItem();
        String b = blade(s);
        if (b == null) return;
        int n = (style(s) + 1) % 3;
        s.getOrCreateTag().putInt("eb_style", n);
        say(p, NAMES.get(b)[n]);
    }

    public static float breath(PlayerEntity p) {
        return p.getPersistentData().contains("eb_breath") ? p.getPersistentData().getFloat("eb_breath") : 100F;
    }

    @SubscribeEvent
    public static void use(PlayerInteractEvent.RightClickItem e) {
        if (e.getHand() != Hand.MAIN_HAND) return;
        PlayerEntity p = e.getPlayer();
        ItemStack s = p.getMainHandItem();
        String b = blade(s);
        if (b == null) return;
        e.setCanceled(true);
        e.setCancellationResult(ActionResultType.SUCCESS);
        if (p.level.isClientSide) return;
        if (p.isShiftKeyDown()) { next(p); return; }
        if (p.getCooldowns().isOnCooldown(s.getItem())) return;
        int n = style(s);
        float have = breath(p);
        if (have < COST[n]) { say(p, "Не хватает дыхания"); return; }
        p.getPersistentData().putFloat("eb_breath", have - COST[n]);
        Net.sendBreath((ServerPlayerEntity) p, have - COST[n]);
        p.getCooldowns().addCooldown(s.getItem(), 30);
        p.swing(Hand.MAIN_HAND, true);
        say(p, NAMES.get(b)[n]);
        ServerWorld w = (ServerWorld) p.level;
        w.playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundCategory.PLAYERS, 1F, 0.8F + n * 0.2F);
        if (n == 0) dash(w, p, b);
        else if (n == 1) vortex(w, p, b);
        else wave(w, p, b);
    }

    private static IParticleData particle(String b) {
        switch (b) {
            case "water_katana": return ParticleTypes.SPLASH;
            case "flame_katana": return ParticleTypes.FLAME;
            case "tanjiro_katana": return ParticleTypes.SOUL_FIRE_FLAME;
            case "love_katana": return ParticleTypes.HEART;
            case "zenitsu_blade": return new RedstoneParticleData(1F, 0.9F, 0F, 1.2F);
            case "inosuke_blade": return ParticleTypes.CLOUD;
            case "shinobu_blade": return ParticleTypes.DRAGON_BREATH;
            default: return ParticleTypes.WITCH;
        }
    }

    private static void dot(ServerWorld w, String b, double x, double y, double z) {
        w.sendParticles(particle(b), x, y, z, 1, 0.05, 0.05, 0.05, 0);
    }

    private static void hit(ServerWorld w, PlayerEntity p, String b, Vector3d at, double r, float dmg, Set<Integer> done) {
        AxisBox: {
            net.minecraft.util.math.AxisAlignedBB box = new net.minecraft.util.math.AxisAlignedBB(
                    at.x - r, at.y - 1.5, at.z - r, at.x + r, at.y + 1.5, at.z + r);
            for (LivingEntity t : w.getEntitiesOfClass(LivingEntity.class, box, x -> x != p && x.isAlive())) {
                if (Ids.slayer(t) || t instanceof PlayerEntity) continue;
                if (t instanceof TameableEntity && ((TameableEntity) t).isTame()) continue;
                if (!done.add(t.getId())) continue;
                t.hurt(DamageSource.playerAttack(p), dmg);
                t.knockback(0.6F, p.getX() - t.getX(), p.getZ() - t.getZ());
                if (b.equals("flame_katana") || b.equals("tanjiro_katana")) t.setSecondsOnFire(4);
                if (b.equals("water_katana")) t.addEffect(new EffectInstance(Effects.MOVEMENT_SLOWDOWN, 80, 1));
                if (b.equals("shinobu_blade")) t.addEffect(new EffectInstance(Effects.POISON, 120, 2));
                if (b.equals("kokushibo_blade")) t.addEffect(new EffectInstance(Effects.WITHER, 80, 1));
            }
        }
    }

    private static Vector3d flat(PlayerEntity p) {
        Vector3d l = p.getLookAngle();
        return new Vector3d(l.x, 0, l.z).normalize();
    }

    private static void dash(ServerWorld w, PlayerEntity p, String b) {
        Vector3d d = flat(p);
        p.setDeltaMovement(d.x * 1.8, 0.25, d.z * 1.8);
        p.hurtMarked = true;
        Set<Integer> done = new HashSet<>();
        int[] t = {0};
        TASKS.add(() -> {
            for (int i = 0; i < 6; i++) dot(w, b, p.getX() + (w.random.nextDouble() - 0.5), p.getY() + 0.3 + i * 0.25, p.getZ() + (w.random.nextDouble() - 0.5));
            hit(w, p, b, p.position().add(0, 1, 0), 2.0, 11F, done);
            return ++t[0] >= 10 || !p.isAlive();
        });
    }

    private static void vortex(ServerWorld w, PlayerEntity p, String b) {
        Set<Integer> done = new HashSet<>();
        int[] t = {0};
        TASKS.add(() -> {
            double r = 1.5 + t[0] * 0.25;
            for (int i = 0; i < 12; i++) {
                double a = i * Math.PI / 6 + t[0] * 0.5;
                dot(w, b, p.getX() + Math.cos(a) * r, p.getY() + 0.2 + t[0] * 0.15, p.getZ() + Math.sin(a) * r);
            }
            hit(w, p, b, p.position().add(0, 1, 0), r + 0.5, 9F, done);
            return ++t[0] >= 12 || !p.isAlive();
        });
    }

    private static void wave(ServerWorld w, PlayerEntity p, String b) {
        Vector3d d = flat(p);
        Vector3d start = p.position().add(0, 1, 0);
        Set<Integer> done = new HashSet<>();
        int[] t = {0};
        TASKS.add(() -> {
            Vector3d c = start.add(d.scale(1 + t[0] * 0.8));
            for (int i = -8; i <= 8; i++) {
                double side = i * 0.3, back = i * i * 0.025;
                dot(w, b, c.x - d.z * side - d.x * back, c.y, c.z + d.x * side - d.z * back);
            }
            hit(w, p, b, c, 2.2, 10F, done);
            return ++t[0] >= 18;
        });
    }

    @SubscribeEvent
    public static void tasks(TickEvent.ServerTickEvent e) {
        if (e.phase == TickEvent.Phase.END) TASKS.removeIf(Task::tick);
    }

    @SubscribeEvent
    public static void regen(TickEvent.PlayerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.player instanceof ServerPlayerEntity)) return;
        float v = Math.min(100F, breath(e.player) + 0.35F);
        e.player.getPersistentData().putFloat("eb_breath", v);
        if (e.player.tickCount % 4 == 0) Net.sendBreath((ServerPlayerEntity) e.player, v);
    }
}
''')

java('v4/ClientHud.java', r'''
package com.elementalblades.v4;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.AbstractGui;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderGameOverlayEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Ids.MOD, value = Dist.CLIENT)
public final class ClientHud {
    @SubscribeEvent
    public static void draw(RenderGameOverlayEvent.Post e) {
        if (e.getType() != RenderGameOverlayEvent.ElementType.ALL) return;
        PlayerEntity p = Minecraft.getInstance().player;
        if (p == null || p.isSpectator()) return;
        int x = e.getWindow().getGuiScaledWidth() / 2 + 10;
        int y = e.getWindow().getGuiScaledHeight() - (p.getAirSupply() < p.getMaxAirSupply() ? 57 : 47);
        int fill = (int) (79 * Net.clientBreath / 100F);
        AbstractGui.fill(e.getMatrixStack(), x, y, x + 81, y + 5, 0xFF101830);
        AbstractGui.fill(e.getMatrixStack(), x + 1, y + 1, x + 1 + fill, y + 4, 0xFF35C8FF);
        AbstractGui.fill(e.getMatrixStack(), x + 1, y + 1, x + 1 + fill, y + 2, 0xFFC8F4FF);
    }

    @SubscribeEvent
    public static void swingAir(PlayerInteractEvent.LeftClickEmpty e) {
        if (e.getPlayer().isShiftKeyDown()) Net.CH.sendToServer(new Net.Switch());
    }
}
''')

java('v4/Spawns.java', r'''
package com.elementalblades.v4;

import java.util.Random;
import net.minecraft.entity.*;
import net.minecraft.entity.ai.goal.*;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.util.*;
import net.minecraft.util.math.*;
import net.minecraft.world.*;
import net.minecraft.world.biome.Biome;
import net.minecraft.world.biome.MobSpawnInfo;
import net.minecraft.world.gen.Heightmap;
import net.minecraftforge.event.entity.EntityJoinWorldEvent;
import net.minecraftforge.event.entity.living.*;
import net.minecraftforge.event.world.BiomeLoadingEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

@Mod.EventBusSubscriber(modid = Ids.MOD)
public final class Spawns {
    private static EntityType<?> type(String name) {
        ResourceLocation id = new ResourceLocation(Ids.MOD, name);
        return ForgeRegistries.ENTITIES.containsKey(id) ? ForgeRegistries.ENTITIES.getValue(id) : null;
    }

    private static int weight(String n) {
        switch (n) {
            case "rui": return 20;
            case "nakime": return 14;
            case "akaza": return 6;
            case "douma": return 4;
            case "kokushibo": return 3;
            case "muzan": return 1;
            case "rengoku": return 3;
            default: return 8;
        }
    }

    @SubscribeEvent
    public static void biome(BiomeLoadingEvent e) {
        Biome.Category c = e.getCategory();
        if (c == Biome.Category.NETHER || c == Biome.Category.THEEND || c == Biome.Category.MUSHROOM || c == Biome.Category.NONE) return;
        for (String n : Ids.DEMONS) add(e, n);
        if (c == Biome.Category.PLAINS || c == Biome.Category.FOREST || c == Biome.Category.TAIGA || c == Biome.Category.SAVANNA)
            for (String n : Ids.SLAYERS) add(e, n);
    }

    private static void add(BiomeLoadingEvent e, String n) {
        EntityType<?> t = type(n);
        if (t != null) e.getSpawns().addSpawn(EntityClassification.MONSTER, new MobSpawnInfo.Spawners(t, weight(n), 1, 1));
    }

    @SuppressWarnings("unchecked")
    public static void placements() {
        for (String n : Ids.DEMONS) place(n);
        for (String n : Ids.SLAYERS) place(n);
    }

    @SuppressWarnings("unchecked")
    private static void place(String n) {
        EntityType<?> raw = type(n);
        if (raw == null) return;
        EntityType<MobEntity> t = (EntityType<MobEntity>) raw;
        EntitySpawnPlacementRegistry.register(t, EntitySpawnPlacementRegistry.PlacementType.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                (et, world, reason, pos, random) -> allowed(n, world, reason, pos, random));
    }

    private static boolean allowed(String n, IServerWorld world, SpawnReason reason, BlockPos pos, Random random) {
        if (reason == SpawnReason.CHUNK_GENERATION) return false;
        if (reason != SpawnReason.NATURAL) return true;
        if (world.getLevel().dimension() != World.OVERWORLD) return false;
        if (!world.getBlockState(pos.below()).isFaceSturdy(world, pos.below(), Direction.UP)) return false;
        if (!world.canSeeSky(pos)) return false;
        boolean demon = Ids.DEMONS.contains(n);
        if (demon) {
            if (world.getDifficulty() == Difficulty.PEACEFUL || !world.getLevel().isNight()) return false;
            if (world.getBrightness(LightType.BLOCK, pos) > 7) return false;
        } else if (!world.getLevel().isDay()) return false;
        if (random.nextInt(n.equals("muzan") ? 12 : 4) != 0) return false;
        AxisAlignedBB box = new AxisAlignedBB(pos).inflate(96);
        int same = world.getLevel().getEntitiesOfClass(LivingEntity.class, box, x -> Ids.path(x).equals(n)).size();
        int side = world.getLevel().getEntitiesOfClass(LivingEntity.class, box, x -> demon ? Ids.demon(x) : Ids.slayer(x)).size();
        return same < 1 && side < (demon ? 4 : 2);
    }

    @SubscribeEvent
    public static void natural(LivingSpawnEvent.SpecialSpawn e) {
        if (e.getSpawnReason() == SpawnReason.NATURAL && (Ids.demon(e.getEntity()) || Ids.slayer(e.getEntity())))
            e.getEntity().getPersistentData().putBoolean("eb_natural", true);
    }

    @SubscribeEvent
    public static void cleanup(LivingEvent.LivingUpdateEvent e) {
        LivingEntity m = e.getEntityLiving();
        if (m.level.isClientSide || m.tickCount % 100 != 0 || !m.getPersistentData().getBoolean("eb_natural")) return;
        if (m.level.getNearestPlayer(m, 112) == null) m.remove();
    }

    @SubscribeEvent
    public static void goals(EntityJoinWorldEvent e) {
        if (e.getWorld().isClientSide || !(e.getEntity() instanceof CreatureEntity) || !Ids.slayer(e.getEntity())) return;
        CreatureEntity m = (CreatureEntity) e.getEntity();
        m.targetSelector.addGoal(0, new HurtByTargetGoal(m) {
            @Override
            public boolean canUse() {
                LivingEntity a = m.getLastHurtByMob();
                return a != null && !(a instanceof PlayerEntity) && !Ids.slayer(a) && super.canUse();
            }
        });
        m.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(m, LivingEntity.class, 10, true, false, Ids::enemy));
    }

    @SubscribeEvent
    public static void protect(LivingHurtEvent e) {
        if (!(e.getEntityLiving() instanceof PlayerEntity) || e.getEntityLiving().level.isClientSide) return;
        if (!(e.getSource().getEntity() instanceof LivingEntity)) return;
        LivingEntity a = (LivingEntity) e.getSource().getEntity();
        if (!Ids.enemy(a)) return;
        AxisAlignedBB box = e.getEntityLiving().getBoundingBox().inflate(32);
        for (MobEntity s : e.getEntityLiving().level.getEntitiesOfClass(MobEntity.class, box, Ids::slayer))
            s.setTarget(a);
    }
}
''')

java('v4/Content.java', r'''
package com.elementalblades.v4;

import com.elementalblades.registry.ModItemGroup;
import net.minecraft.block.*;
import net.minecraft.block.material.Material;
import net.minecraft.item.*;
import net.minecraft.util.registry.Registry;
import net.minecraft.util.registry.WorldGenRegistries;
import net.minecraft.util.ResourceLocation;
import net.minecraft.world.gen.GenerationStage;
import net.minecraft.world.gen.feature.*;
import net.minecraft.world.gen.feature.template.BlockMatchRuleTest;
import net.minecraft.world.gen.placement.Placement;
import net.minecraft.world.gen.placement.TopSolidRangeConfig;
import net.minecraft.world.biome.Biome;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.ToolType;
import net.minecraftforge.event.RegistryEvent;
import net.minecraftforge.event.world.BiomeLoadingEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;

@Mod.EventBusSubscriber(modid = Ids.MOD, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class Content {
    private static Block ore;
    private static ConfiguredFeature<?, ?> oreFeature;

    @SubscribeEvent
    public static void blocks(RegistryEvent.Register<Block> e) {
        ore = new OreBlock(AbstractBlock.Properties.of(Material.STONE).strength(3F, 3F)
                .harvestTool(ToolType.PICKAXE).harvestLevel(2).requiresCorrectToolForDrops())
                .setRegistryName(Ids.MOD, "scarlet_ore");
        e.getRegistry().register(ore);
    }

    @SubscribeEvent
    public static void items(RegistryEvent.Register<Item> e) {
        e.getRegistry().register(new BlockItem(ore, new Item.Properties().tab(ModItemGroup.TAB)).setRegistryName(Ids.MOD, "scarlet_ore"));
        e.getRegistry().register(new Item(new Item.Properties().tab(ModItemGroup.TAB)).setRegistryName(Ids.MOD, "scarlet_ingot"));
        e.getRegistry().register(new Item(new Item.Properties().tab(ModItemGroup.TAB)).setRegistryName(Ids.MOD, "katana_hilt"));
    }

    @SubscribeEvent
    public static void setup(FMLCommonSetupEvent e) {
        Net.init();
        MinecraftForge.EVENT_BUS.addListener(Content::oreGen);
        e.enqueueWork(() -> {
            Spawns.placements();
            oreFeature = Registry.register(WorldGenRegistries.CONFIGURED_FEATURE, new ResourceLocation(Ids.MOD, "scarlet_ore"),
                    Feature.ORE.configured(new OreFeatureConfig(new BlockMatchRuleTest(Blocks.STONE), ore.defaultBlockState(), 6))
                            .decorated(Placement.RANGE.configured(new TopSolidRangeConfig(5, 0, 31)))
                            .squared().count(8));
        });
    }

    private static void oreGen(BiomeLoadingEvent e) {
        if (e.getCategory() == Biome.Category.NETHER || e.getCategory() == Biome.Category.THEEND || oreFeature == null) return;
        e.getGeneration().addFeature(GenerationStage.Decoration.UNDERGROUND_ORES, oreFeature);
    }
}
''')

def png(path, pixel):
    raw = b''.join(b'\x00' + b''.join(bytes(pixel(x, y)) for x in range(16)) for y in range(16))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 16, 16, 8, 6, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

A = RES + 'assets/elementalblades/'
spots = {(3,3),(4,3),(4,4),(10,2),(11,2),(11,3),(7,8),(8,8),(8,9),(7,9),(3,12),(4,12),(12,11),(12,12),(13,11)}
def ore_px(x, y):
    if (x, y) in spots: return (220, 30, 55, 255)
    if (x-1, y) in spots or (x, y-1) in spots: return (110, 15, 30, 255)
    g = 115 + (x*7 + y*13) % 5 * 6
    return (g, g, g, 255)
def ingot_px(x, y):
    if 5 <= y <= 11 and 2 + (11-y)//2 <= x <= 13 - (y-5)//3:
        if y in (5, 11): return (105, 10, 30, 255)
        return (245, 90, 105, 255) if y < 8 else (190, 25, 50, 255)
    return (0, 0, 0, 0)
def hilt_px(x, y):
    d = x + y - 15
    if abs(d) <= 1 and x <= 9:
        return (35, 30, 40, 255) if x % 3 else (170, 30, 45, 255)
    if 8 <= x <= 12 and abs((x - y) - 5) <= 1: return (230, 185, 60, 255)
    return (0, 0, 0, 0)

png(A + 'textures/block/scarlet_ore.png', ore_px)
png(A + 'textures/item/scarlet_ingot.png', ingot_px)
png(A + 'textures/item/katana_hilt.png', hilt_px)
js(A + 'blockstates/scarlet_ore.json', {"variants": {"": {"model": "elementalblades:block/scarlet_ore"}}})
js(A + 'models/block/scarlet_ore.json', {"parent": "block/cube_all", "textures": {"all": "elementalblades:block/scarlet_ore"}})
js(A + 'models/item/scarlet_ore.json', {"parent": "elementalblades:block/scarlet_ore"})
for n in ('scarlet_ingot', 'katana_hilt'):
    js(A + 'models/item/%s.json' % n, {"parent": "item/generated", "textures": {"layer0": "elementalblades:item/" + n}})

D = RES + 'data/elementalblades/'
js(D + 'loot_tables/blocks/scarlet_ore.json', {"type": "minecraft:block", "pools": [{"rolls": 1,
    "entries": [{"type": "minecraft:item", "name": "elementalblades:scarlet_ore"}],
    "conditions": [{"condition": "minecraft:survives_explosion"}]}]})

def item(n):
    return {"item": n if ':' in n else 'minecraft:' + n}
E = 'elementalblades:'
def shaped(result, pattern, key):
    js(D + 'recipes/%s.json' % result, {"type": "minecraft:crafting_shaped", "pattern": pattern,
        "key": {k: item(v) for k, v in key.items()}, "result": {"item": E + result}})

for kind, time in (('smelting', 200), ('blasting', 100)):
    js(D + 'recipes/scarlet_ingot_%s.json' % kind, {"type": "minecraft:" + kind,
        "ingredient": item(E + 'scarlet_ore'), "result": E + 'scarlet_ingot', "experience": 1.0, "cookingtime": time})

shaped('katana_hilt', ['G', 'L', 'S'], {'G': 'gold_ingot', 'L': 'leather', 'S': 'stick'})
for name, gem in (('water_katana', 'lapis_lazuli'), ('flame_katana', 'blaze_powder'), ('tanjiro_katana', 'charcoal'),
                  ('love_katana', 'pink_dye'), ('zenitsu_blade', 'gold_ingot'), ('inosuke_blade', 'flint'),
                  ('shinobu_blade', 'spider_eye'), ('kokushibo_blade', 'ender_pearl')):
    shaped(name, ['X', 'S', 'H'], {'X': gem, 'S': E + 'scarlet_ingot', 'H': E + 'katana_hilt'})
shaped('demon_biwa', [' PT', 'PST', 'PP '], {'P': 'oak_planks', 'T': 'string', 'S': E + 'scarlet_ingot'})
shaped('blood_demon_art', ['GRG', 'RSR', 'GRG'], {'G': 'glass', 'R': 'rotten_flesh', 'S': E + 'scarlet_ingot'})

for armor, wool in (('slayer', 'black'), ('tanjiro', 'green'), ('zenitsu', 'yellow'), ('nezuko', 'pink'), ('mitsuri', 'white')):
    for part, pattern in (('helmet', ['WSW', 'W W']), ('chestplate', ['W W', 'WSW', 'WWW']),
                          ('leggings', ['WSW', 'W W', 'W W']), ('boots', ['W W', 'S S'])):
        shaped(armor + '_' + part, pattern, {'W': wool + '_wool', 'S': E + 'scarlet_ingot'})

for lang, names in (('ru_ru', ('Алая руда', 'Алый слиток', 'Ручка катаны')),
                    ('en_us', ('Scarlet Ore', 'Scarlet Ingot', 'Katana Hilt'))):
    path = A + 'lang/%s.json' % lang
    data = json.load(open(path, encoding='utf-8-sig')) if os.path.exists(path) else {}
    data['block.elementalblades.scarlet_ore'] = names[0]
    data['item.elementalblades.scarlet_ingot'] = names[1]
    data['item.elementalblades.katana_hilt'] = names[2]
    js(path, data)

def sub(path, pattern, repl):
    text = open(path, encoding='utf-8').read()
    write(path, re.sub(pattern, repl, text, flags=re.M))

sub('gradle.properties', r'^mod_version\s*=.*$', 'mod_version=4.0.0')
sub(RES + 'META-INF/mods.toml', r'^(\s*)version\s*=\s*"[^"]*"', r'\1version="4.0.0"')
print('OK 4.0.0')
