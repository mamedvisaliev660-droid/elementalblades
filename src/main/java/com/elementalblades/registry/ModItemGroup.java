package com.elementalblades.registry;

import com.elementalblades.ElementalBlades;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;

public final class ModItemGroup {

    public static final ItemGroup TAB = new ItemGroup(ElementalBlades.MOD_ID) {
        @Override
        public ItemStack makeIcon() {
            return new ItemStack(ModItems.WATER_KATANA.get());
        }
    };

    private ModItemGroup() {
    }
}
