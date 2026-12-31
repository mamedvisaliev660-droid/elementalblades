package com.elementalblades.registry;

import com.elementalblades.ElementalBlades;
import com.elementalblades.item.FlameKatanaItem;
import com.elementalblades.item.SlayerArmorItem;
import com.elementalblades.item.WaterKatanaItem;
import net.minecraft.inventory.EquipmentSlotType;
import net.minecraft.item.Item;
import net.minecraftforge.fml.RegistryObject;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;

public final class ModItems {

    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, ElementalBlades.MOD_ID);

    public static final RegistryObject<Item> WATER_KATANA =
            ITEMS.register("water_katana", WaterKatanaItem::new);

    public static final RegistryObject<Item> FLAME_KATANA =
            ITEMS.register("flame_katana", FlameKatanaItem::new);

    public static final RegistryObject<Item> SLAYER_HELMET =
            ITEMS.register("slayer_helmet", () -> new SlayerArmorItem(EquipmentSlotType.HEAD));

    public static final RegistryObject<Item> SLAYER_CHESTPLATE =
            ITEMS.register("slayer_chestplate", () -> new SlayerArmorItem(EquipmentSlotType.CHEST));

    public static final RegistryObject<Item> SLAYER_LEGGINGS =
            ITEMS.register("slayer_leggings", () -> new SlayerArmorItem(EquipmentSlotType.LEGS));

    public static final RegistryObject<Item> SLAYER_BOOTS =
            ITEMS.register("slayer_boots", () -> new SlayerArmorItem(EquipmentSlotType.FEET));

    private ModItems() {
    }
}
