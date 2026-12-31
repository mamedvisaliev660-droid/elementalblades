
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
