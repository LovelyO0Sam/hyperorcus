
undefined4 FUN_0e03e0fc(uint param_1,uint param_2)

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
  FUN_0e03ced8(0x6d,1,0);
  iVar3 = FUN_0e03eb60(0);
  if (iVar3 == DAT_0e03e16c) {
    iVar4 = FUN_0e03eb54(DAT_0e03e170);
    if (iVar4 == iVar3) {
      FUN_0e03eaf8(&local_10);
      puVar1 = DAT_0e03e174;
      *DAT_0e03e174 = local_10 & 0xffffffe0;
      puVar1[1] = uStack_c;
      puVar1 = DAT_0e03e178;
      *DAT_0e03e178 = local_10 & 0xffffffe0;
      puVar1[1] = uStack_c;
      puVar2 = DAT_0e03e17c;
      *DAT_0e03e17c = 0xffffffff;
      puVar2[1] = 0xffffffff;
      FUN_0e03eb28(*(undefined1 *)(DAT_0e03e180 + 8),DAT_0e03e184,0);
      uVar5 = 0;
      *DAT_0e03e188 = 0x10;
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

