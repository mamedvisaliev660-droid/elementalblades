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
