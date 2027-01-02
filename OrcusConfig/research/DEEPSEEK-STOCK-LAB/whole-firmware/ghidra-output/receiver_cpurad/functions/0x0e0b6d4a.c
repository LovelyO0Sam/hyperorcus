
void switchD_0e0b6c9c::caseD_4(void)

{
  int iVar1;
  int unaff_r4;
  int iVar2;
  int iVar3;
  
  iVar2 = *(int *)(unaff_r4 + 0x18);
  *(byte *)(unaff_r4 + 0x70) = *(byte *)(unaff_r4 + 0x70) & 0xfb;
  iVar3 = *(int *)(iVar2 + 8);
  if (*(int *)(*(int *)(iVar2 + 0x10) + 0xa0) << 0x1e < 0) {
    (**(code **)(iVar3 + 0x3c))(iVar2);
    iVar1 = (**(code **)(iVar3 + 0x24))(iVar2,0);
    (**(code **)(iVar3 + 0x40))(iVar2);
    if ((iVar1 == 0) && (iVar2 = FUN_0e0bef9a(), iVar2 == 0)) {
      FUN_0e0bf5ba();
      iVar2 = FUN_0e0bfe1c(*(undefined4 *)(unaff_r4 + 0x18));
      *(undefined1 *)(unaff_r4 + 0x34) = 0;
      *(byte *)(unaff_r4 + 0x70) = *(byte *)(unaff_r4 + 0x70) & 0x97 | (iVar2 == 2) * ' ';
      goto LAB_0e0b6cfe;
    }
  }
  FUN_0e0bf648();
LAB_0e0b6cfe:
  FUN_0e0bf648();
  caseD_6();
  return;
}

