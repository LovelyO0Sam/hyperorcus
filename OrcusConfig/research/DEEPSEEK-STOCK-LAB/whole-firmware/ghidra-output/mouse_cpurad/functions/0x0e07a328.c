
undefined4 FUN_0e07a328(uint param_1,uint param_2)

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
  FUN_0e075828(0x6d,1,0);
  iVar3 = FUN_0e07b078(0);
  if (iVar3 == DAT_0e07a39c) {
    iVar4 = FUN_0e07b06c(DAT_0e07a3a0);
    if (iVar4 == iVar3) {
      FUN_0e07b010(&local_10);
      puVar1 = DAT_0e07a3a4;
      *DAT_0e07a3a4 = local_10 & 0xffffffe0;
      puVar1[1] = uStack_c;
      puVar1 = DAT_0e07a3a8;
      *DAT_0e07a3a8 = local_10 & 0xffffffe0;
      puVar1[1] = uStack_c;
      puVar2 = DAT_0e07a3ac;
      *DAT_0e07a3ac = 0xffffffff;
      puVar2[1] = 0xffffffff;
      FUN_0e07b040(*(undefined1 *)(DAT_0e07a3b0 + 8),DAT_0e07a3b4,0);
      uVar5 = 0;
      *DAT_0e07a3b8 = 0xe080;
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

