
void FUN_0e081a80(int param_1,char *param_2)

{
  char cVar1;
  int iVar2;
  code *pcVar3;
  int *piVar4;
  
  if ((*(char *)(param_1 + 0x34) == '\x02') && (iVar2 = FUN_0e081daa(), iVar2 != 0)) {
    for (piVar4 = *(int **)(iVar2 + 0xc); piVar4 != (int *)0x0; piVar4 = (int *)*piVar4) {
      cVar1 = *param_2;
      if (cVar1 == '\x03') {
        pcVar3 = *(code **)(*(int *)(piVar4[1] + 8) + 0x14);
LAB_0e081ab4:
        if (pcVar3 != (code *)0x0) {
          (*pcVar3)();
        }
      }
      else {
        if (cVar1 == '\x05') {
          pcVar3 = *(code **)(*(int *)(piVar4[1] + 8) + 0x1c);
          goto LAB_0e081ab4;
        }
        if (cVar1 == '\x02') {
          pcVar3 = *(code **)(*(int *)(piVar4[1] + 8) + 0x18);
          goto LAB_0e081ab4;
        }
      }
    }
  }
  return;
}

