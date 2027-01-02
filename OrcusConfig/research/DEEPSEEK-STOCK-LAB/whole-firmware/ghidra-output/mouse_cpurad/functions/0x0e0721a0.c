
void switchD_0e071ff6::caseD_5(void)

{
  int iVar1;
  undefined4 *puVar2;
  byte bVar3;
  int unaff_r4;
  
  iVar1 = DAT_0e072290;
  bVar3 = *(byte *)(unaff_r4 + 6);
  if ((uint)*(byte *)(DAT_0e072290 + 4) != bVar3 - 1) {
    if (2 < bVar3) {
      bVar3 = 3;
    }
    *(byte *)(DAT_0e072290 + 4) = bVar3 - 1;
    FUN_0e0737f4(8,0);
    FUN_0e070b80(3);
  }
  puVar2 = DAT_0e0722a8;
  *(undefined1 *)((int)DAT_0e0722a8 + 9) = 1;
  *puVar2 = 0;
  *(undefined2 *)(puVar2 + 1) = 0;
  *(undefined1 *)((int)puVar2 + 7) = 1;
  *(char *)((int)puVar2 + 6) = *(char *)(iVar1 + 4) + '\x01';
  return;
}

