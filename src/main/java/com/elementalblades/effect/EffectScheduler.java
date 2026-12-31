package com.elementalblades.effect;

import com.elementalblades.ElementalBlades;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.server.FMLServerStoppingEvent;

import java.util.ArrayList;
import java.util.List;

@Mod.EventBusSubscriber(modid = ElementalBlades.MOD_ID)
public final class EffectScheduler {

    private static final List<TickingEffect> ACTIVE = new ArrayList<>();
    private static final List<TickingEffect> PENDING = new ArrayList<>();

    private EffectScheduler() {
    }

    public static void add(TickingEffect effect) {
        PENDING.add(effect);
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        ACTIVE.addAll(PENDING);
        PENDING.clear();
        ACTIVE.removeIf(effect -> !effect.tick());
    }

    @SubscribeEvent
    public static void onServerStopping(FMLServerStoppingEvent event) {
        ACTIVE.clear();
        PENDING.clear();
    }
}
