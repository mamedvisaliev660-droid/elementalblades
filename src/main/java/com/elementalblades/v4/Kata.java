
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
        NAMES.put("water_katana", new String[]{"\u041f\u0435\u0440\u0432\u044b\u0439 \u0441\u0442\u0438\u043b\u044c: \u0420\u0430\u0441\u0441\u0435\u043a\u0430\u044e\u0449\u0430\u044f \u0432\u043e\u0434\u043d\u0430\u044f \u0433\u043b\u0430\u0434\u044c","\u0412\u0442\u043e\u0440\u043e\u0439 \u0441\u0442\u0438\u043b\u044c: \u0412\u043e\u0434\u044f\u043d\u043e\u0435 \u043a\u043e\u043b\u0435\u0441\u043e","\u0414\u0435\u0441\u044f\u0442\u044b\u0439 \u0441\u0442\u0438\u043b\u044c: \u0414\u0440\u0430\u043a\u043e\u043d \u043f\u0435\u0440\u0435\u043c\u0435\u043d"});
        NAMES.put("flame_katana", new String[]{"\u041f\u0435\u0440\u0432\u044b\u0439 \u0441\u0442\u0438\u043b\u044c: \u041d\u0435\u0432\u0435\u0434\u043e\u043c\u044b\u0439 \u043e\u0433\u043e\u043d\u044c","\u0427\u0435\u0442\u0432\u0451\u0440\u0442\u044b\u0439 \u0441\u0442\u0438\u043b\u044c: \u0426\u0432\u0435\u0442\u0443\u0449\u0435\u0435 \u043f\u043b\u0430\u043c\u044f","\u041f\u044f\u0442\u044b\u0439 \u0441\u0442\u0438\u043b\u044c: \u041f\u043b\u0430\u043c\u0435\u043d\u043d\u044b\u0439 \u0442\u0438\u0433\u0440"});
        NAMES.put("tanjiro_katana", new String[]{"\u0422\u0430\u043d\u0435\u0446 \u043e\u0433\u043d\u0435\u043d\u043d\u043e\u0433\u043e \u0431\u043e\u0433\u0430: \u0412\u0430\u043b\u044c\u0441","\u0422\u0430\u043d\u0435\u0446 \u043e\u0433\u043d\u0435\u043d\u043d\u043e\u0433\u043e \u0431\u043e\u0433\u0430: \u041f\u0430\u043b\u044f\u0449\u0435\u0435 \u043a\u043e\u043b\u0435\u0441\u043e","\u0422\u0430\u043d\u0435\u0446 \u043e\u0433\u043d\u0435\u043d\u043d\u043e\u0433\u043e \u0431\u043e\u0433\u0430: \u0421\u043e\u043b\u043d\u0435\u0447\u043d\u044b\u0439 \u0434\u0440\u0430\u043a\u043e\u043d"});
        NAMES.put("love_katana", new String[]{"\u041f\u0435\u0440\u0432\u044b\u0439 \u0441\u0442\u0438\u043b\u044c: \u0422\u0440\u0435\u043f\u0435\u0442 \u043f\u0435\u0440\u0432\u043e\u0439 \u043b\u044e\u0431\u0432\u0438","\u0422\u0440\u0435\u0442\u0438\u0439 \u0441\u0442\u0438\u043b\u044c: \u041a\u043e\u0448\u0430\u0447\u0438\u0439 \u043b\u0438\u0432\u0435\u043d\u044c","\u041f\u044f\u0442\u044b\u0439 \u0441\u0442\u0438\u043b\u044c: \u0414\u0438\u043a\u0438\u0435 \u043a\u043e\u0433\u0442\u0438 \u043b\u044e\u0431\u0432\u0438"});
        NAMES.put("zenitsu_blade", new String[]{"\u041f\u0435\u0440\u0432\u044b\u0439 \u0441\u0442\u0438\u043b\u044c: \u0412\u0441\u043f\u044b\u0448\u043a\u0430 \u0433\u0440\u043e\u043c\u0430","\u0428\u0435\u0441\u0442\u0438\u043a\u0440\u0430\u0442\u043d\u0430\u044f \u0432\u0441\u043f\u044b\u0448\u043a\u0430","\u0421\u0435\u0434\u044c\u043c\u043e\u0439 \u0441\u0442\u0438\u043b\u044c: \u0411\u043e\u0433 \u043e\u0433\u043d\u0435\u043d\u043d\u043e\u0433\u043e \u0433\u0440\u043e\u043c\u0430"});
        NAMES.put("inosuke_blade", new String[]{"\u041f\u0435\u0440\u0432\u044b\u0439 \u043a\u043b\u044b\u043a: \u041f\u0440\u043e\u043d\u0437\u0430\u043d\u0438\u0435","\u041f\u044f\u0442\u044b\u0439 \u043a\u043b\u044b\u043a: \u0411\u0435\u0448\u0435\u043d\u0430\u044f \u0440\u0435\u0437\u043d\u044f","\u0412\u0442\u043e\u0440\u043e\u0439 \u043a\u043b\u044b\u043a: \u0420\u0430\u0437\u0440\u0435\u0437"});
        NAMES.put("shinobu_blade", new String[]{"\u0422\u0430\u043d\u0435\u0446 \u0436\u0430\u043b\u0430: \u0422\u0440\u0435\u043f\u0435\u0442","\u0422\u0430\u043d\u0435\u0446 \u0431\u0430\u0431\u043e\u0447\u043a\u0438: \u041a\u0430\u043f\u0440\u0438\u0437","\u0422\u0430\u043d\u0435\u0446 \u0441\u0442\u0440\u0435\u043a\u043e\u0437\u044b: \u0428\u0435\u0441\u0442\u0438\u0443\u0433\u043e\u043b\u044c\u043d\u0438\u043a"});
        NAMES.put("kokushibo_blade", new String[]{"\u041f\u0435\u0440\u0432\u0430\u044f \u0444\u043e\u0440\u043c\u0430: \u0422\u0451\u043c\u043d\u0430\u044f \u043b\u0443\u043d\u0430","\u0412\u0442\u043e\u0440\u0430\u044f \u0444\u043e\u0440\u043c\u0430: \u041b\u0443\u043d\u0430 \u0432 \u0436\u0435\u043c\u0447\u0443\u0433\u0430\u0445","\u041f\u044f\u0442\u0430\u044f \u0444\u043e\u0440\u043c\u0430: \u041b\u0443\u043d\u043d\u044b\u0439 \u0434\u0443\u0445 \u0431\u0435\u0434\u0441\u0442\u0432\u0438\u0439"});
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
        if (have < COST[n]) { say(p, "\u041d\u0435 \u0445\u0432\u0430\u0442\u0430\u0435\u0442 \u0434\u044b\u0445\u0430\u043d\u0438\u044f"); return; }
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
