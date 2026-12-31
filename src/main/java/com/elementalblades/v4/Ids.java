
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
