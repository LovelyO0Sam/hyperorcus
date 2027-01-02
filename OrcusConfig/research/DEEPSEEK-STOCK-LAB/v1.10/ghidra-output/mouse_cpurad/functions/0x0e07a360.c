
undefined4 FUN_0e07a360(uint param_1,uint param_2)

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
  FUN_0e075850(0x6d,1,0);
  iVar3 = FUN_0e07b0b0(0);
  if (iVar3 == DAT_0e07a3d4) {
    iVar4 = FUN_0e07b0a4(DAT_0e07a3d8);
    if (iVar4 == iVar3) {
      FUN_0e07b048(&local_10);
      puVar1 = DAT_0e07a3dc;
      *DAT_0e07a3dc = local_10 & 0xffffffe0;
      puVar1[1] = uStack_c;
      puVar1 = DAT_0e07a3e0;
      *DAT_0e07a3e0 = local_10 & 0xffffffe0;
      puVar1[1] = uStack_c;
      puVar2 = DAT_0e07a3e4;
      *DAT_0e07a3e4 = 0xffffffff;
      puVar2[1] = 0xffffffff;
      FUN_0e07b078(*(undefined1 *)(DAT_0e07a3e8 + 8),DAT_0e07a3ec,0);
      uVar5 = 0;
      *DAT_0e07a3f0 = 0xe080;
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

