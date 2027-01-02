
void FUN_0e041410(uint *param_1,int param_2,uint param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 unaff_r4;
  uint uVar4;
  undefined4 unaff_r5;
  uint uVar5;
  undefined4 unaff_r6;
  undefined4 unaff_r7;
  uint uVar6;
  undefined4 unaff_r8;
  undefined4 unaff_lr;
  
  if (param_3 < 0x40000) {
    iVar3 = 4;
  }
  else {
    iVar3 = 8;
  }
  uVar5 = param_2 + 7U & 0xfffffff8;
  uVar4 = (param_2 + (param_3 - iVar3) & 0xfffffff8) - uVar5 >> 3;
  *param_1 = uVar5;
  *(uint *)(uVar5 + 8) = uVar4;
  *(undefined4 *)(uVar5 + 0xc) = 0;
  iVar3 = FUN_0e041370(uVar4,uVar4);
  iVar2 = (iVar3 + 5) * 4;
  uVar6 = iVar2 + 7U >> 3;
  iVar2 = iVar2 + -0x10;
  if (iVar3 < -1) {
    iVar2 = 0;
  }
  FUN_0e042fe0(uVar5 + 0x10,0,iVar2);
  FUN_0e041368(uVar5,0,uVar6);
  FUN_0e041316(uVar5,0,0,0);
  uVar1 = FUN_0e041338(uVar5,0,1);
  FUN_0e041368(uVar1,uVar6,uVar4 - uVar6);
  FUN_0e041316(uVar5,uVar6,0,uVar6);
  FUN_0e041368(uVar5,uVar4);
  FUN_0e041316(uVar5,uVar4,0,uVar4 - uVar6);
  iVar2 = FUN_0e041338(uVar5,uVar4,1);
  uVar4 = *(uint *)(iVar2 + 8);
  iVar3 = FUN_0e04132c();
  if ((0x7fff < uVar4) && (iVar3 == 1)) {
    return;
  }
  uVar5 = FUN_0e041370(uVar4,iVar3);
  iVar3 = iVar2 + uVar5 * 4;
  uVar4 = *(uint *)(iVar3 + 0x10);
  if (uVar4 == 0) {
    *(uint *)(iVar2 + 0xc) = *(uint *)(iVar2 + 0xc) | 1 << (uVar5 & 0xff);
    *(uint *)(iVar3 + 0x10) = uVar6;
    FUN_0e041316(iVar2,uVar6,2,uVar6,unaff_r4,unaff_r5,unaff_r6,unaff_r7,unaff_r8,unaff_lr);
    uVar1 = 3;
    uVar4 = uVar6;
  }
  else {
    uVar1 = FUN_0e041300(iVar2,uVar4,2);
    FUN_0e041316(iVar2,uVar6);
    FUN_0e041316(iVar2,uVar6,3,uVar4,unaff_r4,unaff_r5,unaff_r6,unaff_r7,unaff_r8,unaff_lr);
    FUN_0e041316(iVar2,uVar1);
    uVar1 = 2;
  }
  FUN_0e041316(iVar2,uVar4,uVar1);
  return;
}

