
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
