
void FUN_0e06dda0(void)

{
  int *piVar1;
  undefined4 *puVar2;
  undefined4 extraout_r1;
  undefined4 uVar3;
  int iVar4;
  
  FUN_0e075828(0x1a2);
  piVar1 = DAT_0e06de24;
  *(undefined4 *)(DAT_0e06de20 + 0x1b4) = 4;
  iVar4 = *piVar1;
  uVar3 = extraout_r1;
  if (iVar4 == 0) {
    FUN_0e075850(0x1a2,0xfffffffc);
    iVar4 = *piVar1;
    *piVar1 = 1;
    uVar3 = 0;
  }
  FUN_0e07580c(0x1a2,uVar3,iVar4);
  *DAT_0e06de28 = 4;
  puVar2 = DAT_0e06de2c;
  DAT_0e06de2c[0x142] = 3;
  puVar2[0x80] = 1;
  puVar2[0xc1] = 0x10000;
  puVar2[0x144] = 4;
  puVar2[0x150] = 1000;
  puVar2[0x151] = 0;
  puVar2[0x152] = 0;
  puVar2[0x153] = 0;
  puVar2[3] = 1;
  puVar2[1] = 1;
  *puVar2 = 1;
  *DAT_0e06de30 = 1;
  return;
}

