package com.elementalblades;

import com.elementalblades.registry.ModItems;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(ElementalBlades.MOD_ID)
public class ElementalBlades {

    public static final String MOD_ID = "elementalblades";

    public ElementalBlades() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
        ModItems.ITEMS.register(modBus);
    }
}
