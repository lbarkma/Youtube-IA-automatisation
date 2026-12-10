-- Kit avatars v3 Absurville : ~30 avatars R15 « vrais Roblox » (HumanoidDescription, objets gratuits / Roblox uniquement)
-- Tête dynamique par défaut (FaceControls) -> module Emotions compatible. Résultat : ServerStorage.Avatars_v3
local P = game:GetService("Players")
local SS = game:GetService("ServerStorage")
local old = SS:FindFirstChild("Avatars_v3"); if old then old:Destroy() end
local F = Instance.new("Folder"); F.Name = "Avatars_v3"; F.Parent = SS

-- cheveux gratuits Roblox
local H = {bacon = "63690008", charme = "376548738", chignon_lav = "451220849", bleu = "451221329", epi_blond = "376524487",
	lisse_blond = "376526888", brun = "62234425", fille = "48474294", touffe = "20573078", chignon = "62724852"}
-- chapeaux / lunettes gratuits Roblox
local HAT = {casquette = "607702162", casq_rouge = "48474313", fedora = "3033908130", visiere = "2646473721"}
local LUN = {orange = "376527500", aviateur = "376526673"}
-- vêtements classiques gratuits Roblox
local SH = {moto = 144076358, veste_jean = 607785314, sweat_jean = 398633584, raye_jean = 144076436, motif = 3670737444,
	pastel = 398634295, maillot_vert = 382538059, carreaux = 398635081, turquoise = 382537702, pizza = 382537085, guitare = 382538295, violet = 4047886060}
local PA = {jean_vert = 144076760, jean_beau = 398634487, noir_blanc = 398633812, skate = 398635338, short = 382537806,
	noir_basket = 382538503, noir = 382537569, short_blanc = 382537950}
-- vêtements 3D (layered) gratuits
local L = {hoodie_noir = {7192553841, "Jacket"}, hoodie_bleu = {8648389231, "Jacket"}, hoodie_orange = {6984765766, "Jacket"},
	pull_noir = {9240757332, "Sweater"}, pull_beige = {6984769289, "Sweater"}, pull_gris = {9240758221, "Sweater"},
	tee_noir = {7178736794, "TShirt"}, tee_blanc = {7178737816, "TShirt"}, tee_gris = {9112474888, "TShirt"},
	jupe_blanche = {9240776381, "DressSkirt"}}
-- peaux
local PEAU = {claire = Color3.fromRGB(255, 214, 177), rose = Color3.fromRGB(234, 184, 146), mate = Color3.fromRGB(204, 142, 105),
	brune = Color3.fromRGB(160, 100, 70), foncee = Color3.fromRGB(105, 64, 40)}

-- nom, rôle, peau, cheveux, chapeau, lunettes, haut, bas, couches 3D, taille (1 = adulte, 0.78 = enfant)
local ROLES = {
	{"Moi", "ado narrateur", "rose", "bacon", nil, nil, nil, "noir_basket", {"hoodie_orange"}, 0.92},
	{"Garcon", "enfant garçon", "mate", "epi_blond", "casq_rouge", nil, "pizza", "short", nil, 0.78},
	{"Fille", "enfant fille", "claire", "fille", nil, nil, "pastel", "short_blanc", nil, 0.78},
	{"Papa", "papa", "rose", "brun", nil, nil, "carreaux", "jean_beau", nil, 1},
	{"Maman", "maman", "brune", "chignon", nil, nil, nil, "noir", {"pull_beige"}, 1},
	{"Mamie", "mamie", "claire", "chignon_lav", nil, "aviateur", "violet", nil, {"jupe_blanche"}, 0.95},
	{"Papi", "papi", "mate", nil, "fedora", nil, "raye_jean", "noir", nil, 0.95},
	{"Maire", "maire", "rose", "lisse_blond", nil, nil, nil, "noir", {"pull_noir"}, 1},
	{"Boulanger", "boulanger", "claire", "touffe", nil, nil, nil, "noir_blanc", {"tee_blanc"}, 1},
	{"Policier", "policier", "foncee", "brun", "casquette", "aviateur", "moto", "noir", nil, 1},
	{"Ami", "copain", "foncee", "charme", nil, nil, nil, "skate", {"hoodie_bleu"}, 0.9},
	{"Amie", "copine", "rose", "bleu", nil, nil, "turquoise", "jean_vert", nil, 0.9},
}
local PASSANTS = {
	{"rose", "bacon", nil, nil, "guitare", "noir_basket"}, {"brune", "fille", nil, "orange", "motif", "short_blanc"},
	{"claire", nil, "casquette", nil, "maillot_vert", "short"}, {"mate", "chignon", nil, nil, nil, "jean_vert", {"pull_gris"}},
	{"foncee", "touffe", nil, nil, nil, "noir", {"tee_noir"}}, {"claire", "charme", "visiere", nil, "turquoise", "skate"},
	{"rose", "lisse_blond", nil, nil, nil, "jean_beau", {"hoodie_noir"}}, {"brune", "bleu", nil, nil, "pizza", "noir_blanc"},
	{"mate", "epi_blond", nil, "aviateur", "veste_jean", "noir"}, {"claire", "chignon_lav", nil, nil, "pastel", "jean_vert"},
	{"foncee", "brun", "casq_rouge", nil, "raye_jean", "short"}, {"rose", "fille", nil, nil, nil, "noir", {"tee_gris"}},
	{"brune", nil, "fedora", nil, "carreaux", "jean_beau"}, {"claire", "bacon", nil, "orange", "sweat_jean", "skate"},
	{"mate", "charme", nil, nil, nil, "noir_basket", {"pull_noir"}}, {"rose", "chignon", nil, nil, "violet", "short_blanc"},
	{"foncee", "epi_blond", nil, nil, "moto", "jean_vert"}, {"claire", "brun", "casquette", nil, nil, "noir", {"hoodie_bleu"}},
}
for i, p in ipairs(PASSANTS) do
	table.insert(ROLES, {"Passant" .. i, "passant", p[1], p[2], p[3], p[4], p[5], p[6], p[7], (i % 5 == 0) and 0.8 or 1})
end

local rapport = {}
for _, r in ipairs(ROLES) do
	local nom, role, peau, chev, hat, lun, haut, bas, couches, taille = table.unpack(r)
	local d = Instance.new("HumanoidDescription")
	if chev then d.HairAccessory = H[chev] end
	if hat then d.HatAccessory = HAT[hat] end
	if lun then d.FaceAccessory = LUN[lun] end
	if haut then d.Shirt = SH[haut] end
	if bas then d.Pants = PA[bas] end
	local c = PEAU[peau]
	d.HeadColor, d.TorsoColor, d.LeftArmColor, d.RightArmColor, d.LeftLegColor, d.RightLegColor = c, c, c, c, c, c
	d.HeightScale, d.WidthScale, d.HeadScale, d.DepthScale = taille, 0.95 + (taille - 0.78) * 0.2, taille < 0.85 and 1.08 or 1, 0.95 + (taille - 0.78) * 0.2
	d.BodyTypeScale, d.ProportionScale = 0, 0
	if couches then
		local acc = {}
		for k, n in ipairs(couches) do acc[#acc + 1] = {AssetId = L[n][1], AccessoryType = Enum.AccessoryType[L[n][2]], IsLayered = true, Order = k} end
		d:SetAccessories(acc, false)
	end
	local ok, m = pcall(function() return P:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15) end)
	if ok then
		m.Name = nom; m:SetAttribute("Role", role); m:SetAttribute("Kit", "v3")
		local a = m:FindFirstChild("Animate"); if a then a:Destroy() end
		m.Parent = F
		local n = 0; for _, x in ipairs(m:GetChildren()) do if x:IsA("Accessory") then n += 1 end end
		rapport[#rapport + 1] = nom .. " acc=" .. n
	else
		rapport[#rapport + 1] = nom .. " ERR " .. tostring(m)
	end
end
return #F:GetChildren() .. "\n" .. table.concat(rapport, ", ")
