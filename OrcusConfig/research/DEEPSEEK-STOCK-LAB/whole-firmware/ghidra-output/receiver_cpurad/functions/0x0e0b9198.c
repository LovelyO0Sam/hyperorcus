
undefined4 FUN_0e0b9198(uint param_1,uint param_2)

{
  uint *puVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  uint local_10;
  uint uStack_c;
  
  local_10 = param_1;
  uStack_c = param_2;
  FUN_0e0b5750(0x6d,1,0);
  iVar3 = FUN_0e0b9ebc(0);
  if (iVar3 == DAT_0e0b920c) {
    iVar4 = FUN_0e0b9eb0(DAT_0e0b9210);
    if (iVar4 == iVar3) {
      FUN_0e0b9e54(&local_10);
      puVar1 = DAT_0e0b9214;
      *DAT_0e0b9214 = local_10 & 0xffffffe0;
      puVar1[1] = uStack_c;
      puVar1 = DAT_0e0b9218;
      *DAT_0e0b9218 = local_10 & 0xffffffe0;
      puVar1[1] = uStack_c;
      puVar2 = DAT_0e0b921c;
      *DAT_0e0b921c = 0xffffffff;
      puVar2[1] = 0xffffffff;
      FUN_0e0b9e84(*(undefined1 *)(DAT_0e0b9220 + 8),DAT_0e0b9224,0);
      uVar5 = 0;
      *DAT_0e0b9228 = 0xe080;
    }
    else {
      uVar5 = 0xfffffff4;
    }
  }
  else {
    uVar5 = 0xffffffff;
  }
  return uVar5;
}

